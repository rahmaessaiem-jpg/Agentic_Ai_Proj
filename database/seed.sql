-- Synthetic sample data for the Agentic RAG project

INSERT INTO participants (participant_id, age_group, country) VALUES
(1, '18-24', 'Tunisia'),
(2, '18-24', 'France'),
(3, '25-34', 'Tunisia'),
(4, '25-34', 'Germany'),
(5, '35-44', 'France'),
(6, '18-24', 'Germany');

INSERT INTO videos (video_id, title, category, duration_seconds, platform) VALUES
(1, 'Brain Facts in 30 Seconds', 'Education', 30, 'TikTok'),
(2, 'Daily Fitness Challenge', 'Fitness', 45, 'Instagram Reels'),
(3, 'Psychology Facts', 'Psychology', 60, 'TikTok'),
(4, 'Funny Animal Moments', 'Entertainment', 25, 'YouTube Shorts'),
(5, 'Memory Improvement Tips', 'Education', 50, 'YouTube Shorts'),
(6, 'Motivation in 40 Seconds', 'Motivation', 40, 'Instagram Reels'),
(7, 'Attention and Focus Tips', 'Psychology', 55, 'TikTok'),
(8, 'Quick Science Experiment', 'Education', 35, 'YouTube Shorts');

INSERT INTO viewing_sessions (
    session_id,
    participant_id,
    video_id,
    watch_duration_seconds,
    completed,
    self_reported_attention_score,
    session_date
) VALUES
(1, 1, 1, 30, 1, 8, '2026-11-01'),
(2, 1, 3, 45, 0, 7, '2026-11-01'),
(3, 2, 2, 40, 0, 6, '2026-11-02'),
(4, 2, 4, 25, 1, 8, '2026-11-02'),
(5, 3, 5, 50, 1, 9, '2026-11-03'),
(6, 3, 7, 55, 1, 8, '2026-11-03'),
(7, 4, 6, 30, 0, 6, '2026-11-04'),
(8, 4, 8, 35, 1, 7, '2026-11-04'),
(9, 5, 3, 60, 1, 8, '2026-11-05'),
(10, 5, 5, 45, 0, 7, '2026-11-05'),
(11, 6, 1, 20, 0, 5, '2026-11-06'),
(12, 6, 7, 50, 0, 6, '2026-11-06'),
(13, 1, 8, 35, 1, 9, '2026-11-07'),
(14, 2, 5, 50, 1, 8, '2026-11-07'),
(15, 3, 2, 45, 1, 7, '2026-11-08'),
(16, 4, 4, 15, 0, 5, '2026-11-08'),
(17, 5, 6, 40, 1, 8, '2026-11-09'),
(18, 6, 3, 30, 0, 6, '2026-11-09');