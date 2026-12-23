import { useEffect, useRef, useState } from 'react'
import Button from '../../components/Button'
import Alert from '../../components/Alert'
import { getErrorMessage } from '../../utils/errors'
import { documentsService } from './documentsService'
import './QualityFoldersTab.css'

const ACCEPTED_FILES = '.pdf,.png,.jpg,.jpeg,.doc,.docx,.xls,.xlsx,.csv,.txt'

function formatBytes(value) {
  const bytes = Number(value) || 0
  if (bytes < 1024) return `${bytes} B`
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`
}

function formatDate(value) {
  if (!value) return '—'
  const date = new Date(value)
  return Number.isNaN(date.getTime()) ? '—' : date.toLocaleDateString()
}

export default function QualityFoldersTab({ companyId, canEdit = false, refreshVersion = 0 }) {
  const [breadcrumbs, setBreadcrumbs] = useState([{ id: null, name: 'Folders' }])
  const [folders, setFolders] = useState([])
  const [files, setFiles] = useState([])
  const [folderName, setFolderName] = useState('')
  const [loading, setLoading] = useState(true)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')
  const inputRef = useRef(null)
  const currentFolder = breadcrumbs[breadcrumbs.length - 1]

  useEffect(() => {
    setBreadcrumbs([{ id: null, name: 'Folders' }])
  }, [companyId])

  useEffect(() => {
    let active = true
    setLoading(true)
    setError('')
    setFolders([])
    setFiles([])
    Promise.all([
      documentsService.listQualityFolders(companyId, currentFolder.id),
      currentFolder.id ? documentsService.listQualityFolderFiles(companyId, currentFolder.id) : Promise.resolve([]),
    ])
      .then(([folderRows, fileRows]) => {
        if (!active) return
        setFolders(folderRows)
        setFiles(fileRows)
      })
      .catch((err) => {
        if (active) setError(getErrorMessage(err) || 'Folders could not be loaded.')
      })
      .finally(() => {
        if (active) setLoading(false)
      })
    return () => { active = false }
  }, [companyId, currentFolder.id, refreshVersion])

  const openFolder = (folder) => {
    setBreadcrumbs((current) => [...current, { id: folder.id, name: folder.name }])
    setFolderName('')
    setError('')
  }

  const goToBreadcrumb = (index) => {
    setBreadcrumbs((current) => current.slice(0, index + 1))
    setError('')
  }

  const createFolder = async (event) => {
    event.preventDefault()
    const name = folderName.trim()
    if (!name || busy) return
    setBusy(true)
    setError('')
    setSuccess('')
    try {
      await documentsService.createQualityFolder(companyId, { name, parent_id: currentFolder.id })
      setFolderName('')
      setFolders(await documentsService.listQualityFolders(companyId, currentFolder.id))
      setSuccess(`Folder “${name}” created.`)
    } catch (err) {
      setError(getErrorMessage(err) || 'Folder could not be created.')
    } finally {
      setBusy(false)
    }
  }

  const uploadFile = async (event) => {
    const file = event.target.files?.[0]
    if (!file || !currentFolder.id) return
    if (file.size > 20 * 1024 * 1024) {
      setError('Choose a file that is 20 MB or smaller.')
      event.target.value = ''
      return
    }
    setBusy(true)
    setError('')
    setSuccess('')
    try {
      const formData = new FormData()
      formData.append('file', file)
      await documentsService.uploadQualityFolderFile(companyId, currentFolder.id, formData)
      setFiles(await documentsService.listQualityFolderFiles(companyId, currentFolder.id))
      setSuccess(`“${file.name}” uploaded.`)
    } catch (err) {
      setError(getErrorMessage(err) || 'The file could not be uploaded.')
    } finally {
      setBusy(false)
      event.target.value = ''
    }
  }

  const downloadFile = async (file) => {
    setBusy(true)
    setError('')
    try {
      const response = await documentsService.downloadQualityFolderFile(companyId, currentFolder.id, file.id)
      const blobUrl = URL.createObjectURL(response.data)
      const anchor = document.createElement('a')
      anchor.href = blobUrl
      anchor.download = file.original_name
      document.body.appendChild(anchor)
      anchor.click()
      anchor.remove()
      window.setTimeout(() => URL.revokeObjectURL(blobUrl), 1000)
    } catch (err) {
      setError(getErrorMessage(err) || 'The file could not be downloaded.')
    } finally {
      setBusy(false)
    }
  }

  return (
    <section className="qf-panel" aria-labelledby="qf-title">
      <div className="qf-heading">
        <div>
          <p className="qf-eyebrow">Shared company documents</p>
          <h2 id="qf-title">Folders</h2>
          <p className="qf-help">Create folders for QC files. Your company team can open and download the saved files.</p>
        </div>
        {currentFolder.id && canEdit && (
          <>
            <input
              ref={inputRef}
              className="qf-file-input"
              type="file"
              accept={ACCEPTED_FILES}
              onChange={uploadFile}
              aria-label="Choose a file to upload"
            />
            <Button variant="primary" disabled={busy} onClick={() => inputRef.current?.click()}>
              {busy ? 'Please wait…' : '↑ Upload file'}
            </Button>
          </>
        )}
      </div>

      <nav className="qf-breadcrumbs" aria-label="Folder path">
        {breadcrumbs.map((crumb, index) => (
          <span className="qf-crumb" key={`${crumb.id ?? 'root'}-${index}`}>
            {index > 0 && <span className="qf-crumb-separator" aria-hidden="true">/</span>}
            <button type="button" disabled={index === breadcrumbs.length - 1} onClick={() => goToBreadcrumb(index)}>
              {crumb.name}
            </button>
          </span>
        ))}
      </nav>

      {error && <div className="qf-message"><Alert type="error">{error}</Alert></div>}
      {success && <p className="qf-success" role="status">{success}</p>}

      {canEdit && (
        <form className="qf-create-form" onSubmit={createFolder}>
          <label htmlFor="qf-folder-name">{currentFolder.id ? 'Create a subfolder' : 'Create a folder'}</label>
          <div className="qf-create-controls">
            <input
              id="qf-folder-name"
              type="text"
              maxLength={100}
              value={folderName}
              onChange={(event) => setFolderName(event.target.value)}
              placeholder="e.g. Supplier COAs or Stability Reports"
            />
            <Button type="submit" variant="secondary" disabled={busy || !folderName.trim()}>
              + New folder
            </Button>
          </div>
        </form>
      )}

      <div className="qf-section-title">
        <h3>{currentFolder.id ? 'Folders and files here' : 'Company folders'}</h3>
        <span>{folders.length} folder{folders.length === 1 ? '' : 's'}{currentFolder.id ? ` · ${files.length} file${files.length === 1 ? '' : 's'}` : ''}</span>
      </div>

      {loading ? (
        <div className="qf-empty">Loading folders…</div>
      ) : (
        <>
          {folders.length > 0 && (
            <div className="qf-folder-grid">
              {folders.map((folder) => (
                <button type="button" className="qf-folder-card" key={folder.id} onClick={() => openFolder(folder)}>
                  <span className="qf-folder-icon" aria-hidden="true">📁</span>
                  <span className="qf-folder-info">
                    <strong>{folder.name}</strong>
                    <small>{folder.child_folder_count} subfolders · {folder.file_count} files</small>
                  </span>
                  <span className="qf-folder-open" aria-hidden="true">›</span>
                </button>
              ))}
            </div>
          )}

          {currentFolder.id && files.length > 0 && (
            <div className="qf-file-list">
              {files.map((file) => (
                <div className="qf-file-row" key={file.id}>
                  <span className="qf-file-icon" aria-hidden="true">📄</span>
                  <span className="qf-file-info">
                    <strong title={file.original_name}>{file.original_name}</strong>
                    <small>{formatBytes(file.file_size)} · Uploaded by {file.uploaded_by_name} · {formatDate(file.uploaded_at)}</small>
                  </span>
                  <Button variant="secondary" size="sm" disabled={busy} onClick={() => downloadFile(file)}>
                    ↓ Download
                  </Button>
                </div>
              ))}
            </div>
          )}

          {!folders.length && (!currentFolder.id || !files.length) && (
            <div className="qf-empty">
              <span className="qf-empty-icon" aria-hidden="true">📂</span>
              <strong>{currentFolder.id ? 'This folder is empty' : 'No folders yet'}</strong>
              <span>{canEdit ? 'Create a folder above to organize your files.' : 'Folders created by your team will appear here.'}</span>
            </div>
          )}

          {currentFolder.id && canEdit && (
            <p className="qf-file-note">Supported: PDF, images, Word, Excel, CSV and TXT. Maximum 20 MB per file.</p>
          )}
        </>
      )}
    </section>
  )
}
