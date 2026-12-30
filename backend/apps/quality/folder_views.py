import mimetypes
import os

from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError, transaction
from django.db.models import Count
from django.http import FileResponse, Http404
from django.utils.decorators import method_decorator
from django.views.decorators.cache import never_cache
from rest_framework import exceptions, status
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.audit.services import record
from apps.companies.services import active_companies_for_user
from apps.permissions.services import user_has_page_access
from apps.quality.document_services import calculate_file_hash_and_size
from apps.quality.folder_serializers import (
    QualityDocumentFileSerializer,
    QualityDocumentUploadSerializer,
    QualityFolderCreateSerializer,
    QualityFolderSerializer,
)
from apps.quality.models import QualityDocumentFile, QualityDocumentFolder


def _company_for_folder_request(request, company_id, *, edit=False):
    company = active_companies_for_user(request.user).filter(pk=company_id).first()
    if company is None:
        raise exceptions.NotFound("Company not found or access denied.")
    if getattr(request.user, "page_access_configured", False) and not request.user.is_superuser:
        pages = ("quality_control", "quality_assurance") if edit else (
            "quality_control", "quality_assurance", "production", "records",
        )
        if not any(user_has_page_access(request.user, page, edit=edit) for page in pages):
            action = "manage" if edit else "view"
            raise exceptions.PermissionDenied(f"You do not have permission to {action} quality folders.")
    return company


def _serialize_folders(queryset):
    rows = queryset.annotate(file_count=Count("files", distinct=True), child_folder_count=Count("children", distinct=True))
    return QualityFolderSerializer(rows, many=True).data


@method_decorator(never_cache, name="dispatch")
class QualityFolderListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, company_id):
        company = _company_for_folder_request(request, company_id)
        parent_id = request.query_params.get("parent_id")
        if parent_id in (None, "", "root"):
            parent_id = None
        else:
            try:
                parent_id = int(parent_id)
            except (TypeError, ValueError):
                raise exceptions.ValidationError({"parent_id": "Enter a valid folder ID."})
            if not QualityDocumentFolder.objects.filter(pk=parent_id, company=company).exists():
                raise exceptions.NotFound("Folder not found.")
        folders = QualityDocumentFolder.objects.filter(company=company, parent_id=parent_id)
        return Response(_serialize_folders(folders))

    def post(self, request, company_id):
        company = _company_for_folder_request(request, company_id, edit=True)
        serializer = QualityFolderCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        parent_id = serializer.validated_data.get("parent_id")
        parent = None
        if parent_id is not None:
            parent = QualityDocumentFolder.objects.filter(pk=parent_id, company=company).first()
            if parent is None:
                raise exceptions.NotFound("Parent folder not found.")

        name = serializer.validated_data["name"]
        try:
            with transaction.atomic():
                folder = QualityDocumentFolder.objects.create(
                    company=company,
                    parent=parent,
                    name=name,
                    created_by=request.user,
                )
                record(
                    actor=request.user,
                    action="quality_folder.created",
                    target_type="QualityDocumentFolder",
                    target_id=folder.pk,
                    company=company,
                    after={"name": folder.name, "parent_id": folder.parent_id},
                )
        except IntegrityError:
            raise exceptions.ValidationError({"name": "A folder with this name already exists here."})
        folder = QualityDocumentFolder.objects.filter(pk=folder.pk).annotate(
            file_count=Count("files", distinct=True), child_folder_count=Count("children", distinct=True)
        ).first()
        return Response(QualityFolderSerializer(folder).data, status=status.HTTP_201_CREATED)


@method_decorator(never_cache, name="dispatch")
class QualityFolderFilesView(APIView):
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def get(self, request, company_id, folder_id):
        company = _company_for_folder_request(request, company_id)
        if not QualityDocumentFolder.objects.filter(pk=folder_id, company=company).exists():
            raise exceptions.NotFound("Folder not found.")
        files = QualityDocumentFile.objects.filter(company=company, folder_id=folder_id).select_related("uploaded_by")
        return Response(QualityDocumentFileSerializer(files, many=True).data)

    def post(self, request, company_id, folder_id):
        company = _company_for_folder_request(request, company_id, edit=True)
        serializer = QualityDocumentUploadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        file_obj = serializer.validated_data["file"]
        try:
            with transaction.atomic():
                folder = QualityDocumentFolder.objects.select_for_update().filter(
                    pk=folder_id, company=company
                ).first()
                if folder is None:
                    raise exceptions.NotFound("Folder not found.")
                checksum, size = calculate_file_hash_and_size(file_obj)
                if QualityDocumentFile.objects.filter(folder=folder, sha256_checksum=checksum).exists():
                    raise exceptions.ValidationError({"file": "This file is already uploaded in this folder."})
                mime_type, _ = mimetypes.guess_type(file_obj.name)
                document = QualityDocumentFile.objects.create(
                    company=company,
                    folder=folder,
                    original_name=os.path.basename(file_obj.name.replace("\\", "/"))[:255],
                    file=file_obj,
                    file_size=size,
                    mime_type=mime_type or "application/octet-stream",
                    sha256_checksum=checksum,
                    uploaded_by=request.user,
                )
                record(
                    actor=request.user,
                    action="quality_folder.file_uploaded",
                    target_type="QualityDocumentFile",
                    target_id=document.pk,
                    company=company,
                    after={"folder_id": folder.id, "name": document.original_name, "size": document.file_size},
                )
        except IntegrityError:
            raise exceptions.ValidationError({"file": "This file is already uploaded in this folder."})
        except DjangoValidationError as exc:
            raise exceptions.ValidationError(exc.message_dict if hasattr(exc, "message_dict") else exc.messages)

        return Response(QualityDocumentFileSerializer(document).data, status=status.HTTP_201_CREATED)


@method_decorator(never_cache, name="dispatch")
class QualityFolderFileDownloadView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, company_id, folder_id, file_id):
        company = _company_for_folder_request(request, company_id)
        document = QualityDocumentFile.objects.filter(
            pk=file_id, folder_id=folder_id, company=company
        ).first()
        if document is None or not document.file:
            raise Http404("File not found.")
        try:
            file_stream = document.file.open("rb")
        except (FileNotFoundError, OSError, ValueError):
            raise Http404("File is missing from storage.")
        response = FileResponse(
            file_stream,
            as_attachment=True,
            filename=os.path.basename(document.original_name),
            content_type="application/octet-stream",
        )
        response["X-Content-Type-Options"] = "nosniff"
        return response
