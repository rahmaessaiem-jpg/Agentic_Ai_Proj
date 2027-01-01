CREATE TABLE IF NOT EXISTS participants (
    participant_id INTEGER PRIMARY KEY,
    age_group TEXT NOT NULL,
    country TEXT
);

CREATE TABLE IF NOT EXISTS videos (
    video_id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    category TEXT NOT NULL,
    duration_seconds INTEGER NOT NULL,
    platform TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS viewing_sessions (
    session_id INTEGER PRIMARY KEY,
    participant_id INTEGER NOT NULL,
    video_id INTEGER NOT NULL,
    watch_duration_seconds INTEGER NOT NULL,
    completed INTEGER NOT NULL,
    self_reported_attention_score INTEGER,
    session_date TEXT NOT NULL,

    FOREIGN KEY (participant_id)
        REFERENCES participants(participant_id),

    FOREIGN KEY (video_id)
        REFERENCES videos(video_id)
);