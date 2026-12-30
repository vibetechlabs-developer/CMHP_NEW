import os

from rest_framework import serializers

from apps.quality.models import QualityDocumentFile, QualityDocumentFolder

MAX_QUALITY_FILE_SIZE = 20 * 1024 * 1024
ALLOWED_QUALITY_FILE_EXTENSIONS = {
    ".pdf", ".png", ".jpg", ".jpeg", ".doc", ".docx", ".xls", ".xlsx", ".csv", ".txt",
}


class QualityFolderSerializer(serializers.ModelSerializer):
    parent_id = serializers.IntegerField(read_only=True)
    file_count = serializers.IntegerField(read_only=True)
    child_folder_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = QualityDocumentFolder
        fields = ["id", "name", "parent_id", "file_count", "child_folder_count", "created_at", "updated_at"]
        read_only_fields = fields


class QualityFolderCreateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=100, trim_whitespace=True)
    parent_id = serializers.IntegerField(required=False, allow_null=True, min_value=1)

    def validate_name(self, value):
        value = value.strip()
        if not value or value in {".", ".."}:
            raise serializers.ValidationError("Enter a folder name.")
        if any(ord(char) < 32 for char in value) or "/" in value or "\\" in value:
            raise serializers.ValidationError("Folder names cannot contain path separators or control characters.")
        return value


class QualityDocumentFileSerializer(serializers.ModelSerializer):
    download_url = serializers.SerializerMethodField()
    uploaded_by_name = serializers.SerializerMethodField()

    class Meta:
        model = QualityDocumentFile
        fields = ["id", "folder_id", "original_name", "file_size", "mime_type", "uploaded_by_name", "uploaded_at", "download_url"]
        read_only_fields = fields

    def get_download_url(self, obj):
        return f"/api/v1/companies/{obj.company_id}/documents/folders/{obj.folder_id}/files/{obj.pk}/download/"

    def get_uploaded_by_name(self, obj):
        user = obj.uploaded_by
        full_name = f"{user.first_name} {user.last_name}".strip()
        return full_name or user.username or user.email


class QualityDocumentUploadSerializer(serializers.Serializer):
    file = serializers.FileField(required=True, allow_empty_file=False)

    def validate_file(self, value):
        if value.size > MAX_QUALITY_FILE_SIZE:
            raise serializers.ValidationError("Each file must be 20 MB or smaller.")
        filename = os.path.basename(value.name.replace("\\", "/"))
        extension = os.path.splitext(filename)[1].lower()
        if extension not in ALLOWED_QUALITY_FILE_EXTENSIONS:
            raise serializers.ValidationError("Allowed files: PDF, PNG, JPG, DOC/DOCX, XLS/XLSX, CSV and TXT.")
        if any(ord(char) < 32 for char in filename):
            raise serializers.ValidationError("The file name contains unsupported characters.")
        value.name = filename[:255]
        return value
