import React, { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Play, Clock, HardDrive, Trash2, Eye } from 'lucide-react'
import { useVideo } from '../context/VideoContext'
import { videoApi } from '../services/api'
import { Video } from '../types'

const VideoList: React.FC = () => {
  const { state, dispatch } = useVideo()
  const [page, setPage] = useState(1)
  const [totalPages, setTotalPages] = useState(1)

  useEffect(() => {
    fetchVideos()
  }, [page])

  const fetchVideos = async () => {
    try {
      dispatch({ type: 'SET_LOADING', payload: true })
      const response = await videoApi.getVideos(page, 12)
      dispatch({ type: 'SET_VIDEOS', payload: response.videos })
      setTotalPages(Math.ceil(response.total / 12))
    } catch (error) {
      dispatch({ type: 'SET_ERROR', payload: 'Failed to fetch videos' })
    }
  }

  const handleDelete = async (videoId: number) => {
    if (window.confirm('Are you sure you want to delete this video?')) {
      try {
        await videoApi.deleteVideo(videoId)
        dispatch({ type: 'DELETE_VIDEO', payload: videoId })
      } catch (error) {
        dispatch({ type: 'SET_ERROR', payload: 'Failed to delete video' })
      }
    }
  }

  const formatFileSize = (bytes: number): string => {
    const sizes = ['Bytes', 'KB', 'MB', 'GB']
    if (bytes === 0) return '0 Bytes'
    const i = Math.floor(Math.log(bytes) / Math.log(1024))
    return Math.round(bytes / Math.pow(1024, i) * 100) / 100 + ' ' + sizes[i]
  }

  const formatDuration = (seconds?: number): string => {
    if (!seconds) return 'Unknown'
    const mins = Math.floor(seconds / 60)
    const secs = Math.floor(seconds % 60)
    return `${mins}:${secs.toString().padStart(2, '0')}`
  }

  const getStatusColor = (status: string): string => {
    switch (status) {
      case 'processed':
        return 'text-halloween-green'
      case 'processing':
        return 'text-halloween-yellow'
      case 'failed':
        return 'text-halloween-red'
      default:
        return 'text-halloween-gray'
    }
  }

  if (state.loading && state.videos.length === 0) {
    return (
      <div className="space-y-6">
        <div className="text-center">
          <h2 className="spooky-text text-4xl mb-4">🎃 Spooky Video Collection 👻</h2>
          <p className="text-halloween-gray text-lg">Loading your haunted videos...</p>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
          {[...Array(8)].map((_, i) => (
            <div key={i} className="card animate-pulse">
              <div className="skeleton h-48 rounded-lg mb-4"></div>
              <div className="skeleton h-4 rounded mb-2"></div>
              <div className="skeleton h-3 rounded w-2/3"></div>
            </div>
          ))}
        </div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="text-center">
        <h2 className="spooky-text text-4xl mb-4">🎃 Spooky Video Collection 👻</h2>
        <p className="text-halloween-gray text-lg">
          {state.videos.length} haunted videos in your collection
        </p>
      </div>

      {/* Error Message */}
      {state.error && (
        <div className="bg-halloween-red/20 border border-halloween-red/50 rounded-lg p-4 text-center">
          <p className="text-halloween-red">{state.error}</p>
        </div>
      )}

      {/* Video Grid */}
      {state.videos.length === 0 ? (
        <div className="text-center py-12">
          <div className="text-6xl mb-4">🎬</div>
          <h3 className="text-2xl font-bold text-halloween-gray mb-2">No Videos Yet</h3>
          <p className="text-halloween-gray mb-6">Upload your first spooky video to get started!</p>
          <Link to="/upload" className="btn-primary">
            Upload Video
          </Link>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
          {state.videos.map((video) => (
            <div key={video.id} className="card group hover:scale-105 transition-all duration-300">
              {/* Video Thumbnail */}
              <div className="relative mb-4">
                <div className="aspect-video bg-spooky-dark-gray rounded-lg flex items-center justify-center">
                  {video.status === 'processed' ? (
                    <div className="text-center">
                      <Play className="h-12 w-12 text-halloween-orange mx-auto mb-2" />
                      <span className="text-sm text-halloween-gray">Ready to stream</span>
                    </div>
                  ) : video.status === 'processing' ? (
                    <div className="text-center">
                      <div className="animate-spin h-12 w-12 border-4 border-halloween-orange border-t-transparent rounded-full mx-auto mb-2"></div>
                      <span className="text-sm text-halloween-yellow">Processing...</span>
                    </div>
                  ) : (
                    <div className="text-center">
                      <div className="h-12 w-12 bg-halloween-gray rounded-full mx-auto mb-2 flex items-center justify-center">
                        <span className="text-xs">📹</span>
                      </div>
                      <span className="text-sm text-halloween-gray">Uploaded</span>
                    </div>
                  )}
                </div>
                
                {/* Status Badge */}
                <div className={`absolute top-2 right-2 px-2 py-1 rounded-full text-xs font-medium ${getStatusColor(video.status)} bg-spooky-black/80`}>
                  {video.status}
                </div>
              </div>

              {/* Video Info */}
              <div className="space-y-2">
                <h3 className="font-bold text-lg text-white group-hover:text-halloween-orange transition-colors line-clamp-2">
                  {video.title}
                </h3>
                
                {video.description && (
                  <p className="text-halloween-gray text-sm line-clamp-2">
                    {video.description}
                  </p>
                )}

                <div className="flex items-center justify-between text-sm text-halloween-gray">
                  <div className="flex items-center space-x-1">
                    <Clock className="h-4 w-4" />
                    <span>{formatDuration(video.duration)}</span>
                  </div>
                  <div className="flex items-center space-x-1">
                    <HardDrive className="h-4 w-4" />
                    <span>{formatFileSize(video.file_size)}</span>
                  </div>
                </div>

                <div className="text-xs text-halloween-gray">
                  {new Date(video.created_at).toLocaleDateString()}
                </div>
              </div>

              {/* Actions */}
              <div className="flex space-x-2 mt-4">
                {video.status === 'processed' ? (
                  <Link
                    to={`/video/${video.id}`}
                    className="flex-1 btn-primary flex items-center justify-center space-x-2"
                  >
                    <Eye className="h-4 w-4" />
                    <span>Watch</span>
                  </Link>
                ) : (
                  <button
                    disabled
                    className="flex-1 bg-halloween-gray/50 text-halloween-gray py-2 px-4 rounded-lg cursor-not-allowed"
                  >
                    {video.status === 'processing' ? 'Processing...' : 'Not Ready'}
                  </button>
                )}
                
                <button
                  onClick={() => handleDelete(video.id)}
                  className="btn-secondary p-2 hover:bg-halloween-red hover:text-white transition-all duration-200"
                  title="Delete video"
                >
                  <Trash2 className="h-4 w-4" />
                </button>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Pagination */}
      {totalPages > 1 && (
        <div className="flex justify-center space-x-2">
          <button
            onClick={() => setPage(page - 1)}
            disabled={page === 1}
            className="btn-secondary disabled:opacity-50 disabled:cursor-not-allowed"
          >
            Previous
          </button>
          
          <span className="flex items-center px-4 py-2 text-halloween-gray">
            Page {page} of {totalPages}
          </span>
          
          <button
            onClick={() => setPage(page + 1)}
            disabled={page === totalPages}
            className="btn-secondary disabled:opacity-50 disabled:cursor-not-allowed"
          >
            Next
          </button>
        </div>
      )}
    </div>
  )
}

export default VideoList





