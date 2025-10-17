import React, { createContext, useContext, useReducer, ReactNode } from 'react'
import { Video, VideoListResponse } from '../types'

interface VideoState {
  videos: Video[]
  loading: boolean
  error: string | null
  currentVideo: Video | null
}

type VideoAction =
  | { type: 'SET_LOADING'; payload: boolean }
  | { type: 'SET_VIDEOS'; payload: Video[] }
  | { type: 'SET_ERROR'; payload: string | null }
  | { type: 'SET_CURRENT_VIDEO'; payload: Video | null }
  | { type: 'ADD_VIDEO'; payload: Video }
  | { type: 'UPDATE_VIDEO'; payload: Video }
  | { type: 'DELETE_VIDEO'; payload: number }

const initialState: VideoState = {
  videos: [],
  loading: false,
  error: null,
  currentVideo: null,
}

const videoReducer = (state: VideoState, action: VideoAction): VideoState => {
  switch (action.type) {
    case 'SET_LOADING':
      return { ...state, loading: action.payload }
    case 'SET_VIDEOS':
      return { ...state, videos: action.payload, loading: false }
    case 'SET_ERROR':
      return { ...state, error: action.payload, loading: false }
    case 'SET_CURRENT_VIDEO':
      return { ...state, currentVideo: action.payload }
    case 'ADD_VIDEO':
      return { ...state, videos: [action.payload, ...state.videos] }
    case 'UPDATE_VIDEO':
      return {
        ...state,
        videos: state.videos.map(video =>
          video.id === action.payload.id ? action.payload : video
        ),
        currentVideo: state.currentVideo?.id === action.payload.id ? action.payload : state.currentVideo,
      }
    case 'DELETE_VIDEO':
      return {
        ...state,
        videos: state.videos.filter(video => video.id !== action.payload),
        currentVideo: state.currentVideo?.id === action.payload ? null : state.currentVideo,
      }
    default:
      return state
  }
}

interface VideoContextType {
  state: VideoState
  dispatch: React.Dispatch<VideoAction>
}

const VideoContext = createContext<VideoContextType | undefined>(undefined)

export const useVideo = () => {
  const context = useContext(VideoContext)
  if (context === undefined) {
    throw new Error('useVideo must be used within a VideoProvider')
  }
  return context
}

interface VideoProviderProps {
  children: ReactNode
}

export const VideoProvider: React.FC<VideoProviderProps> = ({ children }) => {
  const [state, dispatch] = useReducer(videoReducer, initialState)

  return (
    <VideoContext.Provider value={{ state, dispatch }}>
      {children}
    </VideoContext.Provider>
  )
}





