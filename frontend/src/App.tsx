import React from 'react'
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'
import Header from './components/Header'
import VideoList from './components/VideoList'
import VideoPlayer from './components/VideoPlayer'
import UploadVideo from './components/UploadVideo'
import { VideoProvider } from './context/VideoContext'

function App() {
  return (
    <VideoProvider>
      <Router>
        <div className="min-h-screen bg-spooky-black">
          <Header />
          <main className="container mx-auto px-4 py-8">
            <Routes>
              <Route path="/" element={<VideoList />} />
              <Route path="/upload" element={<UploadVideo />} />
              <Route path="/video/:id" element={<VideoPlayer />} />
            </Routes>
          </main>
        </div>
      </Router>
    </VideoProvider>
  )
}

export default App





