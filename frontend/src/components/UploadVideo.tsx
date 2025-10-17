import React, { useState, useRef } from 'react'
import { useNavigate } from 'react-router-dom'
import { Upload, FileVideo, AlertCircle, CheckCircle, Loader } from 'lucide-react'
import { useVideo } from '../context/VideoContext'
import { videoApi } from '../services/api'

const UploadVideo: React.FC = () => {
  const navigate = useNavigate()
  const { dispatch } = useVideo()
  const fileInputRef = useRef<HTMLInputElement>(null)
  
  const [file, setFile] = useState<File | null>(null)
  const [title, setTitle] = useState('')
  const [description, setDescription] = useState('')
  const [uploading, setUploading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [success, setSuccess] = useState(false)

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFile = e.target.files?.[0]
    if (selectedFile) {
      // Validate file type
      const allowedTypes = ['video/mp4', 'video/avi', 'video/mov', 'video/mkv']
      if (!allowedTypes.includes(selectedFile.type)) {
        setError('Please select a valid video file (MP4, AVI, MOV, MKV)')
        return
      }

      // Validate file size (5GB limit)
      const maxSize = 5 * 1024 * 1024 * 1024 // 5GB
      if (selectedFile.size > maxSize) {
        setError('File size must be less than 5GB')
        return
      }

      setFile(selectedFile)
      setError(null)
      
      // Auto-fill title if empty
      if (!title) {
        const nameWithoutExt = selectedFile.name.replace(/\.[^/.]+$/, '')
        setTitle(nameWithoutExt)
      }
    }
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    
    if (!file || !title.trim()) {
      setError('Please select a file and enter a title')
      return
    }

    setUploading(true)
    setError(null)

    try {
      const response = await videoApi.uploadVideo(file, title.trim(), description.trim() || undefined)
      
      // Add video to context (it will be in 'uploaded' status initially)
      const newVideo = {
        id: response.video_id,
        title: title.trim(),
        description: description.trim() || undefined,
        filename: response.filename,
        original_filename: file.name,
        file_size: file.size,
        duration: undefined,
        status: 'uploaded',
        created_at: new Date().toISOString(),
        updated_at: undefined,
        user_id: 1,
        variants: []
      }
      
      dispatch({ type: 'ADD_VIDEO', payload: newVideo })
      setSuccess(true)
      
      // Redirect to video list after a short delay
      setTimeout(() => {
        navigate('/')
      }, 2000)
      
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Upload failed. Please try again.')
    } finally {
      setUploading(false)
    }
  }

  const formatFileSize = (bytes: number): string => {
    const sizes = ['Bytes', 'KB', 'MB', 'GB']
    if (bytes === 0) return '0 Bytes'
    const i = Math.floor(Math.log(bytes) / Math.log(1024))
    return Math.round(bytes / Math.pow(1024, i) * 100) / 100 + ' ' + sizes[i]
  }

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault()
  }

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault()
    const droppedFile = e.dataTransfer.files[0]
    if (droppedFile) {
      const event = {
        target: { files: [droppedFile] }
      } as React.ChangeEvent<HTMLInputElement>
      handleFileSelect(event)
    }
  }

  if (success) {
    return (
      <div className="max-w-2xl mx-auto text-center">
        <div className="card">
          <CheckCircle className="h-16 w-16 text-halloween-green mx-auto mb-4" />
          <h2 className="text-2xl font-bold text-halloween-green mb-4">Upload Successful! 🎃</h2>
          <p className="text-halloween-gray mb-6">
            Your spooky video has been uploaded and is being processed. 
            You'll be able to watch it once transcoding is complete.
          </p>
          <div className="animate-pulse text-halloween-orange">
            Redirecting to video list...
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="max-w-2xl mx-auto">
      <div className="text-center mb-8">
        <h2 className="spooky-text text-4xl mb-4">🎬 Upload Spooky Video 👻</h2>
        <p className="text-halloween-gray text-lg">
          Share your haunted videos with the world
        </p>
      </div>

      <div className="card">
        <form onSubmit={handleSubmit} className="space-y-6">
          {/* File Upload Area */}
          <div>
            <label className="block text-sm font-medium text-white mb-2">
              Video File
            </label>
            <div
              className={`border-2 border-dashed rounded-lg p-8 text-center transition-colors ${
                file
                  ? 'border-halloween-green bg-halloween-green/10'
                  : 'border-halloween-gray hover:border-halloween-orange'
              }`}
              onDragOver={handleDragOver}
              onDrop={handleDrop}
            >
              {file ? (
                <div className="space-y-2">
                  <FileVideo className="h-12 w-12 text-halloween-green mx-auto" />
                  <p className="text-halloween-green font-medium">{file.name}</p>
                  <p className="text-halloween-gray text-sm">{formatFileSize(file.size)}</p>
                  <button
                    type="button"
                    onClick={() => {
                      setFile(null)
                      if (fileInputRef.current) {
                        fileInputRef.current.value = ''
                      }
                    }}
                    className="text-halloween-red hover:text-halloween-red/80 text-sm"
                  >
                    Remove file
                  </button>
                </div>
              ) : (
                <div className="space-y-2">
                  <Upload className="h-12 w-12 text-halloween-gray mx-auto" />
                  <p className="text-halloween-gray">
                    Drag and drop your video here, or{' '}
                    <button
                      type="button"
                      onClick={() => fileInputRef.current?.click()}
                      className="text-halloween-orange hover:text-halloween-orange/80 underline"
                    >
                      browse files
                    </button>
                  </p>
                  <p className="text-halloween-gray text-sm">
                    Supports MP4, AVI, MOV, MKV (max 5GB)
                  </p>
                </div>
              )}
            </div>
            <input
              ref={fileInputRef}
              type="file"
              accept="video/mp4,video/avi,video/mov,video/mkv"
              onChange={handleFileSelect}
              className="hidden"
            />
          </div>

          {/* Title */}
          <div>
            <label htmlFor="title" className="block text-sm font-medium text-white mb-2">
              Title *
            </label>
            <input
              type="text"
              id="title"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              className="input-field w-full"
              placeholder="Enter a spooky title for your video"
              required
            />
          </div>

          {/* Description */}
          <div>
            <label htmlFor="description" className="block text-sm font-medium text-white mb-2">
              Description
            </label>
            <textarea
              id="description"
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              className="input-field w-full h-24 resize-none"
              placeholder="Describe your haunted video (optional)"
            />
          </div>

          {/* Error Message */}
          {error && (
            <div className="bg-halloween-red/20 border border-halloween-red/50 rounded-lg p-4 flex items-center space-x-2">
              <AlertCircle className="h-5 w-5 text-halloween-red flex-shrink-0" />
              <p className="text-halloween-red">{error}</p>
            </div>
          )}

          {/* Submit Button */}
          <button
            type="submit"
            disabled={!file || !title.trim() || uploading}
            className="w-full btn-primary disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center space-x-2"
          >
            {uploading ? (
              <>
                <Loader className="h-5 w-5 animate-spin" />
                <span>Uploading...</span>
              </>
            ) : (
              <>
                <Upload className="h-5 w-5" />
                <span>Upload Video</span>
              </>
            )}
          </button>
        </form>
      </div>

      {/* Upload Tips */}
      <div className="mt-8 card">
        <h3 className="text-lg font-bold text-halloween-orange mb-4">📝 Upload Tips</h3>
        <ul className="space-y-2 text-halloween-gray">
          <li>• Supported formats: MP4, AVI, MOV, MKV</li>
          <li>• Maximum file size: 5GB</li>
          <li>• Videos will be automatically transcoded to multiple quality levels</li>
          <li>• Processing time depends on video length and size</li>
          <li>• You'll be notified when your video is ready to stream</li>
        </ul>
      </div>
    </div>
  )
}

export default UploadVideo
