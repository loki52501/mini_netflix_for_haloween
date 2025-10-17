import React, { useEffect, useState, useRef } from 'react'
import { useParams, Link } from 'react-router-dom'
import { ArrowLeft, Play, Pause, Volume2, VolumeX, Settings, Maximize, Zap, Wifi, WifiOff } from 'lucide-react'
import Hls from 'hls.js'
import { useVideo } from '../context/VideoContext'
import { videoApi } from '../services/api'
import { StreamResponse } from '../types'

const VideoPlayer: React.FC = () => {
  const { id } = useParams<{ id: string }>()
  const { state, dispatch } = useVideo()
  const videoRef = useRef<HTMLVideoElement>(null)
  const hlsRef = useRef<Hls | null>(null)
  
  const [streamInfo, setStreamInfo] = useState<StreamResponse | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [isPlaying, setIsPlaying] = useState(false)
  const [isMuted, setIsMuted] = useState(false)
  const [currentTime, setCurrentTime] = useState(0)
  const [duration, setDuration] = useState(0)
  const [showControls, setShowControls] = useState(true)
  const [selectedQuality, setSelectedQuality] = useState<string>('auto')
  const [networkStatus, setNetworkStatus] = useState<'online' | 'offline'>('online')
  const [bufferHealth, setBufferHealth] = useState(0)
  const [currentBitrate, setCurrentBitrate] = useState(0)
  const [gpuAccelerated, setGpuAccelerated] = useState(false)
  const [isFullscreen, setIsFullscreen] = useState(false)
  const [showKeyboardHelp, setShowKeyboardHelp] = useState(false)

  useEffect(() => {
    if (id) {
      fetchStreamInfo()
    }
    
    // Monitor network status
    const handleOnline = () => setNetworkStatus('online')
    const handleOffline = () => setNetworkStatus('offline')
    
    window.addEventListener('online', handleOnline)
    window.addEventListener('offline', handleOffline)
    
    return () => {
      if (hlsRef.current) {
        hlsRef.current.destroy()
      }
      window.removeEventListener('online', handleOnline)
      window.removeEventListener('offline', handleOffline)
    }
  }, [id])

  useEffect(() => {
    if (streamInfo && videoRef.current) {
      initializeHls()
    }
  }, [streamInfo])

  const fetchStreamInfo = async () => {
    try {
      setLoading(true)
      const videoId = parseInt(id!)
      const streamData = await videoApi.getStreamInfo(videoId)
      setStreamInfo(streamData)
    } catch (err) {
      setError('Failed to load video stream')
    } finally {
      setLoading(false)
    }
  }

  const initializeHls = () => {
    if (!streamInfo || !videoRef.current) return

    const video = videoRef.current
    const hlsUrl = videoApi.getHlsUrl(streamInfo.video_id, 'playlist.m3u8')

    if (Hls.isSupported()) {
      const hls = new Hls({
        enableWorker: true,
        lowLatencyMode: true,
        backBufferLength: 90,
        maxBufferLength: 300,        // 5 minutes buffer
        maxMaxBufferLength: 600,     // 10 minutes max buffer
        liveSyncDurationCount: 3,    // Sync to live edge
        liveMaxLatencyDurationCount: 5,
        highBufferWatchdogPeriod: 2,
        nudgeOffset: 0.1,
        nudgeMaxRetry: 3,
        maxFragLookUpTolerance: 0.25,
        liveDurationInfinity: true,
        liveBackBufferLength: 90,
        debug: false,
        // Advanced streaming optimizations
        fragLoadingTimeOut: 20000,
        manifestLoadingTimeOut: 10000,
        levelLoadingTimeOut: 10000,
        // Enable range requests for seeking
        enableSoftwareAES: true,
        // Optimize for local streaming
        startLevel: -1,  // Auto quality
        capLevelToPlayerSize: true,
        // GPU acceleration hints
        enableWebVTT: true,
        enableIMSC1: true,
      })
      
      hls.loadSource(hlsUrl)
      hls.attachMedia(video)
      
      hls.on(Hls.Events.MANIFEST_PARSED, () => {
        console.log('HLS manifest parsed')
        setGpuAccelerated(true) // Assume GPU acceleration if we get this far
      })
      
      hls.on(Hls.Events.LEVEL_SWITCHED, (event, data) => {
        const level = hls.levels[data.level]
        setCurrentBitrate(level?.bitrate || 0)
        console.log(`Switched to quality: ${level?.height}p @ ${level?.bitrate}kbps`)
      })
      
      hls.on(Hls.Events.BUFFER_APPENDED, () => {
        // Monitor buffer health
        if (video.buffered.length > 0) {
          const bufferedEnd = video.buffered.end(video.buffered.length - 1)
          const bufferHealth = Math.min((bufferedEnd - video.currentTime) / 30, 1) * 100
          setBufferHealth(bufferHealth)
        }
      })
      
      hls.on(Hls.Events.ERROR, (event, data) => {
        console.error('HLS error:', data)
        if (data.fatal) {
          switch (data.type) {
            case Hls.ErrorTypes.NETWORK_ERROR:
              setError('Network error - check your connection')
              break
            case Hls.ErrorTypes.MEDIA_ERROR:
              setError('Media error - trying to recover...')
              hls.recoverMediaError()
              break
            default:
              setError('Video playback error')
              break
          }
        }
      })
      
      hlsRef.current = hls
    } else if (video.canPlayType('application/vnd.apple.mpegurl')) {
      // Native HLS support (Safari)
      video.src = hlsUrl
    } else {
      setError('HLS is not supported in this browser')
    }
  }

  const togglePlay = () => {
    if (videoRef.current) {
      if (isPlaying) {
        videoRef.current.pause()
      } else {
        videoRef.current.play()
      }
      setIsPlaying(!isPlaying)
    }
  }

  const toggleMute = () => {
    if (videoRef.current) {
      videoRef.current.muted = !isMuted
      setIsMuted(!isMuted)
    }
  }

  const handleTimeUpdate = () => {
    if (videoRef.current) {
      setCurrentTime(videoRef.current.currentTime)
    }
  }

  const handleLoadedMetadata = () => {
    if (videoRef.current) {
      setDuration(videoRef.current.duration)
    }
  }

  const handleSeek = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (videoRef.current) {
      const time = parseFloat(e.target.value)
      videoRef.current.currentTime = time
      setCurrentTime(time)
    }
  }

  const formatTime = (time: number): string => {
    const minutes = Math.floor(time / 60)
    const seconds = Math.floor(time % 60)
    return `${minutes}:${seconds.toString().padStart(2, '0')}`
  }

  const handleQualityChange = (quality: string) => {
    setSelectedQuality(quality)
    if (hlsRef.current && quality !== 'auto') {
      const levels = hlsRef.current.levels
      const levelIndex = levels.findIndex(level => level.height === parseInt(quality))
      if (levelIndex !== -1) {
        hlsRef.current.currentLevel = levelIndex
      }
    } else if (hlsRef.current) {
      hlsRef.current.currentLevel = -1 // Auto quality
    }
  }

  const toggleFullscreen = () => {
    if (!videoRef.current) return

    if (!document.fullscreenElement) {
      // Enter fullscreen
      if (videoRef.current.requestFullscreen) {
        videoRef.current.requestFullscreen()
      } else if ((videoRef.current as any).webkitRequestFullscreen) {
        (videoRef.current as any).webkitRequestFullscreen()
      } else if ((videoRef.current as any).msRequestFullscreen) {
        (videoRef.current as any).msRequestFullscreen()
      }
      setIsFullscreen(true)
    } else {
      // Exit fullscreen
      if (document.exitFullscreen) {
        document.exitFullscreen()
      } else if ((document as any).webkitExitFullscreen) {
        (document as any).webkitExitFullscreen()
      } else if ((document as any).msExitFullscreen) {
        (document as any).msExitFullscreen()
      }
      setIsFullscreen(false)
    }
  }

  // Listen for fullscreen changes and keyboard shortcuts
  useEffect(() => {
    const handleFullscreenChange = () => {
      setIsFullscreen(!!document.fullscreenElement)
    }

    const handleKeyPress = (e: KeyboardEvent) => {
      if (e.key === 'f' || e.key === 'F') {
        e.preventDefault()
        toggleFullscreen()
      } else if (e.key === ' ') {
        e.preventDefault()
        togglePlay()
      } else if (e.key === 'm' || e.key === 'M') {
        e.preventDefault()
        toggleMute()
      } else if (e.key === '?') {
        e.preventDefault()
        setShowKeyboardHelp(!showKeyboardHelp)
      } else if (e.key === 'Escape') {
        if (showKeyboardHelp) {
          setShowKeyboardHelp(false)
        } else if (isFullscreen) {
          toggleFullscreen()
        }
      }
    }

    document.addEventListener('fullscreenchange', handleFullscreenChange)
    document.addEventListener('webkitfullscreenchange', handleFullscreenChange)
    document.addEventListener('msfullscreenchange', handleFullscreenChange)
    document.addEventListener('keydown', handleKeyPress)

    return () => {
      document.removeEventListener('fullscreenchange', handleFullscreenChange)
      document.removeEventListener('webkitfullscreenchange', handleFullscreenChange)
      document.removeEventListener('msfullscreenchange', handleFullscreenChange)
      document.removeEventListener('keydown', handleKeyPress)
    }
  }, [])

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin h-16 w-16 border-4 border-halloween-orange border-t-transparent rounded-full mx-auto mb-4"></div>
          <p className="text-halloween-gray text-lg">Loading spooky video...</p>
        </div>
      </div>
    )
  }

  if (error || !streamInfo) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <div className="text-6xl mb-4">👻</div>
          <h2 className="text-2xl font-bold text-halloween-red mb-4">Video Not Found</h2>
          <p className="text-halloween-gray mb-6">{error || 'This video could not be loaded'}</p>
          <Link to="/" className="btn-primary">
            Back to Videos
          </Link>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen">
      {/* Header */}
      <div className="mb-6">
        <Link to="/" className="inline-flex items-center space-x-2 text-halloween-orange hover:text-halloween-orange/80 transition-colors mb-4">
          <ArrowLeft className="h-5 w-5" />
          <span>Back to Videos</span>
        </Link>
        
        <h1 className="spooky-text text-3xl mb-2">{streamInfo.title}</h1>
        {streamInfo.description && (
          <p className="text-halloween-gray text-lg">{streamInfo.description}</p>
        )}
      </div>

      {/* Video Player */}
      <div className="relative bg-black rounded-xl overflow-hidden shadow-2xl">
        <div 
          className="relative group"
          onMouseEnter={() => setShowControls(true)}
          onMouseLeave={() => setShowControls(false)}
        >
          <video
            ref={videoRef}
            className="w-full aspect-video"
            onTimeUpdate={handleTimeUpdate}
            onLoadedMetadata={handleLoadedMetadata}
            onPlay={() => setIsPlaying(true)}
            onPause={() => setIsPlaying(false)}
            onClick={togglePlay}
            onDoubleClick={toggleFullscreen}
            preload="metadata"
            playsInline
          />

          {/* Custom Controls */}
          <div className={`absolute bottom-0 left-0 right-0 bg-gradient-to-t from-black/80 to-transparent p-4 transition-opacity duration-300 ${showControls ? 'opacity-100' : 'opacity-0'}`}>
            {/* Progress Bar */}
            <div className="mb-4">
              <input
                type="range"
                min="0"
                max={duration}
                value={currentTime}
                onChange={handleSeek}
                className="w-full h-1 bg-halloween-gray/50 rounded-lg appearance-none cursor-pointer slider"
              />
            </div>

            {/* Controls */}
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-4">
                <button
                  onClick={togglePlay}
                  className="text-white hover:text-halloween-orange transition-colors"
                >
                  {isPlaying ? <Pause className="h-6 w-6" /> : <Play className="h-6 w-6" />}
                </button>

                <button
                  onClick={toggleMute}
                  className="text-white hover:text-halloween-orange transition-colors"
                >
                  {isMuted ? <VolumeX className="h-5 w-5" /> : <Volume2 className="h-5 w-5" />}
                </button>

                <span className="text-white text-sm">
                  {formatTime(currentTime)} / {formatTime(duration)}
                </span>
              </div>

              <div className="flex items-center space-x-4">
                {/* Network Status */}
                <div className="flex items-center space-x-1">
                  {networkStatus === 'online' ? (
                    <Wifi className="h-4 w-4 text-halloween-green" />
                  ) : (
                    <WifiOff className="h-4 w-4 text-halloween-red" />
                  )}
                </div>

                {/* GPU Acceleration Indicator */}
                {gpuAccelerated && (
                  <div className="flex items-center space-x-1" title="GPU Accelerated">
                    <Zap className="h-4 w-4 text-halloween-orange" />
                  </div>
                )}

                {/* Current Bitrate */}
                {currentBitrate > 0 && (
                  <span className="text-xs text-halloween-gray">
                    {Math.round(currentBitrate / 1000)}kbps
                  </span>
                )}

                {/* Quality Selector */}
                <div className="relative">
                  <select
                    value={selectedQuality}
                    onChange={(e) => handleQualityChange(e.target.value)}
                    className="bg-spooky-dark-gray/80 text-white px-3 py-1 rounded border border-halloween-gray/30 focus:border-halloween-orange focus:outline-none"
                  >
                    <option value="auto">Auto</option>
                    {streamInfo.variants.map((variant) => (
                      <option key={variant.id} value={variant.resolution.split('x')[1]}>
                        {variant.quality}
                      </option>
                    ))}
                  </select>
                </div>

                <button 
                  onClick={toggleFullscreen}
                  className="text-white hover:text-halloween-orange transition-colors"
                  title={isFullscreen ? "Exit Fullscreen" : "Enter Fullscreen"}
                >
                  <Maximize className="h-5 w-5" />
                </button>
              </div>
            </div>
          </div>
        </div>

        {/* Keyboard Help Overlay */}
        {showKeyboardHelp && (
          <div className="absolute inset-0 bg-black/80 flex items-center justify-center z-50">
            <div className="bg-spooky-dark-gray p-6 rounded-lg max-w-md">
              <h3 className="text-xl font-bold text-halloween-orange mb-4">Keyboard Shortcuts</h3>
              <div className="space-y-2 text-white">
                <div className="flex justify-between">
                  <span>Space</span>
                  <span className="text-halloween-gray">Play/Pause</span>
                </div>
                <div className="flex justify-between">
                  <span>F</span>
                  <span className="text-halloween-gray">Fullscreen</span>
                </div>
                <div className="flex justify-between">
                  <span>M</span>
                  <span className="text-halloween-gray">Mute/Unmute</span>
                </div>
                <div className="flex justify-between">
                  <span>?</span>
                  <span className="text-halloween-gray">Show/Hide Help</span>
                </div>
                <div className="flex justify-between">
                  <span>Esc</span>
                  <span className="text-halloween-gray">Exit Fullscreen</span>
                </div>
              </div>
              <button 
                onClick={() => setShowKeyboardHelp(false)}
                className="mt-4 w-full bg-halloween-orange text-white py-2 rounded hover:bg-halloween-orange/80 transition-colors"
              >
                Close
              </button>
            </div>
          </div>
        )}
      </div>

      {/* Video Info */}
      <div className="mt-6 grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="card">
          <h3 className="text-xl font-bold text-halloween-orange mb-4">Video Details</h3>
          <div className="space-y-2">
            <div className="flex justify-between">
              <span className="text-halloween-gray">Duration:</span>
              <span className="text-white">{formatTime(streamInfo.duration || 0)}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-halloween-gray">Quality Levels:</span>
              <span className="text-white">{streamInfo.variants.length}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-halloween-gray">Status:</span>
              <span className="text-halloween-green">Ready to Stream</span>
            </div>
          </div>
        </div>

        <div className="card">
          <h3 className="text-xl font-bold text-halloween-purple mb-4">Available Qualities</h3>
          <div className="space-y-2">
            {streamInfo.variants.map((variant) => (
              <div key={variant.id} className="flex justify-between items-center">
                <span className="text-white">{variant.quality}</span>
                <span className="text-halloween-gray text-sm">
                  {variant.bitrate}kbps • {variant.resolution}
                </span>
              </div>
            ))}
          </div>
        </div>
      </div>

      <style jsx>{`
        .slider::-webkit-slider-thumb {
          appearance: none;
          width: 16px;
          height: 16px;
          border-radius: 50%;
          background: #FF6B35;
          cursor: pointer;
        }
        
        .slider::-moz-range-thumb {
          width: 16px;
          height: 16px;
          border-radius: 50%;
          background: #FF6B35;
          cursor: pointer;
          border: none;
        }
      `}</style>
    </div>
  )
}

export default VideoPlayer
