-- Create database schema for video streaming platform

-- Videos table
CREATE TABLE IF NOT EXISTS videos (
    id SERIAL PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    filename VARCHAR(255) NOT NULL,
    original_filename VARCHAR(255) NOT NULL,
    file_size BIGINT NOT NULL,
    duration DECIMAL(10,2),
    status VARCHAR(50) DEFAULT 'uploaded',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    user_id INTEGER DEFAULT 1
);

-- Video variants table for different quality levels
CREATE TABLE IF NOT EXISTS video_variants (
    id SERIAL PRIMARY KEY,
    video_id INTEGER REFERENCES videos(id) ON DELETE CASCADE,
    quality VARCHAR(20) NOT NULL, -- '1080p', '720p', '480p', '360p'
    bitrate INTEGER NOT NULL,
    resolution VARCHAR(20) NOT NULL,
    file_path VARCHAR(500) NOT NULL,
    status VARCHAR(50) DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Transcoding jobs table
CREATE TABLE IF NOT EXISTS transcoding_jobs (
    id SERIAL PRIMARY KEY,
    video_id INTEGER REFERENCES videos(id) ON DELETE CASCADE,
    job_id VARCHAR(255) UNIQUE NOT NULL,
    status VARCHAR(50) DEFAULT 'pending',
    progress INTEGER DEFAULT 0,
    error_message TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_videos_status ON videos(status);
CREATE INDEX IF NOT EXISTS idx_videos_created_at ON videos(created_at);
CREATE INDEX IF NOT EXISTS idx_video_variants_video_id ON video_variants(video_id);
CREATE INDEX IF NOT EXISTS idx_transcoding_jobs_status ON transcoding_jobs(status);
CREATE INDEX IF NOT EXISTS idx_transcoding_jobs_video_id ON transcoding_jobs(video_id);

-- Insert sample data
INSERT INTO videos (title, description, filename, original_filename, file_size, duration, status) VALUES
('Halloween Night', 'A spooky Halloween video for testing', 'sample_halloween.mp4', 'sample_halloween.mp4', 10485760, 30.5, 'processed')
ON CONFLICT DO NOTHING;

