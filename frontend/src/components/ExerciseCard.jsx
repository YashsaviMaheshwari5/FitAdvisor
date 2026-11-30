import React, { useState } from 'react';

export default function ExerciseCard({ exercise, index }) {
  const [activeTab, setActiveTab] = useState('image'); // 'image' | 'video'
  const [isVideoLoaded, setIsVideoLoaded] = useState(false);

  const videoId = exercise.VideoId || 'xUm0BiZCWlQ';
  const imageUrl = exercise.ImageUrl || (exercise.TitleImage ? `/generated_exercises/${exercise.TitleImage}` : null);

  const handleTabChange = (tab) => {
    setActiveTab(tab);
    if (tab === 'image') {
      setIsVideoLoaded(false); // resets video to pause/stop audio
    }
  };

  const handlePlayVideo = () => {
    setIsVideoLoaded(true);
  };

  return (
    <div className="workout-detail-card">
      <div className="card-media-container">
        <div className="media-tabs" role="tablist">
          <button
            type="button"
            className={`media-tab ${activeTab === 'image' ? 'active' : ''}`}
            onClick={() => handleTabChange('image')}
            title="View Illustration"
          >
            <svg
              width="13"
              height="13"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              strokeWidth="2"
              strokeLinecap="round"
              strokeLinejoin="round"
            >
              <rect x="3" y="3" width="18" height="18" rx="2" ry="2" />
              <circle cx="8.5" cy="8.5" r="1.5" />
              <polyline points="21 15 16 10 5 21" />
            </svg>
            <span>Image</span>
          </button>
          <button
            type="button"
            className={`media-tab ${activeTab === 'video' ? 'active' : ''}`}
            onClick={() => handleTabChange('video')}
            title="Watch Video Tutorial"
          >
            <svg width="13" height="13" viewBox="0 0 24 24" fill="currentColor">
              <path d="M8 5v14l11-7z" />
            </svg>
            <span>Video Demo</span>
          </button>
        </div>

        {/* Image View */}
        <div
          className={`media-panel panel-image ${activeTab === 'image' ? 'active' : ''}`}
          style={{ display: activeTab === 'image' ? 'block' : 'none' }}
        >
          {imageUrl ? (
            <div className="exercise-image-wrapper">
              <img
                className="exercise-image"
                src={imageUrl}
                alt={exercise.Title}
                loading="lazy"
              />
            </div>
          ) : (
            <div className="missing-exercise-image">
              <span>
                {exercise.Title}
                <br />
                <small className="muted">
                  {exercise.Focus || exercise.BodyPart} &bull;{' '}
                  {exercise.DisplayEquipment || exercise.Equipment}
                </small>
              </span>
            </div>
          )}
          {exercise.ImageSource && (
            <p className="image-credit">Source: {exercise.ImageSource}</p>
          )}
        </div>

        {/* Video View */}
        <div
          className={`media-panel panel-video ${activeTab === 'video' ? 'active' : ''}`}
          style={{ display: activeTab === 'video' ? 'block' : 'none' }}
        >
          <div className="exercise-video-wrapper">
            {isVideoLoaded ? (
              <iframe
                src={`https://www.youtube-nocookie.com/embed/${videoId}?autoplay=1&rel=0`}
                title="Exercise Technique Tutorial"
                allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share"
                allowFullScreen
                className="exercise-iframe"
              />
            ) : (
              <div
                className="video-facade"
                style={{
                  backgroundImage: `linear-gradient(rgba(0,0,0,0.25), rgba(0,0,0,0.6)), url('https://img.youtube.com/vi/${videoId}/hqdefault.jpg')`,
                }}
              >
                <button
                  type="button"
                  className="video-play-btn"
                  aria-label="Play Tutorial"
                  onClick={handlePlayVideo}
                >
                  <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor">
                    <path d="M8 5v14l11-7z" />
                  </svg>
                </button>
                <span className="video-tag">YouTube Form Tutorial</span>
              </div>
            )}
          </div>
          <div className="video-credit-bar">
            <span>Technique Tutorial</span>
            <a
              href={`https://www.youtube.com/watch?v=${videoId}`}
              target="_blank"
              rel="noopener noreferrer"
              className="youtube-link"
            >
              Watch on YouTube ↗
            </a>
          </div>
        </div>
      </div>

      <div className="workout-card-heading">
        <div className="exercise-number">{index + 1}</div>
        <div className="workout-card-title">
          <h3>{exercise.Title}</h3>
          <div className="badges">
            <span className="badge badge-blue">
              {exercise.Focus || exercise.BodyPart}
            </span>
            <span className="badge">{exercise.Type}</span>
            <span className="badge">
              {exercise.DisplayLevel || exercise.Level}
            </span>
            <span className="badge">
              {exercise.DisplayEquipment || exercise.Equipment}
            </span>
          </div>
        </div>
      </div>

      <div className="exercise-info">
        <h4>Instructions & Mechanics</h4>
        <p>
          {exercise.Instructions ||
            exercise.Desc ||
            'Perform with controlled form, focusing on the target muscles and full range of motion.'}
        </p>
      </div>

      <div className="workout-meta">
        <div className="meta-item">
          <span>RECOMMENDED SETS</span>
          <strong>{exercise.Sets} Sets</strong>
        </div>
        <div className="meta-item">
          <span>REPETITIONS</span>
          <strong>{exercise.Reps}</strong>
        </div>
      </div>
    </div>
  );
}
