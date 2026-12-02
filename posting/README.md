# 📤 Posting system

Takes the video the user finalised in **🎬 Video Editing**, asks **📊 Account Analytics** for the best
day + time, writes the caption itself, shows the plan for the user's "ok", then posts the Reel on the
brand's Instagram + Facebook at that time. Skill: `.claude/skills/post-video/SKILL.md`.

Chats (tag `posting`): "📤 Posting · System" (builds this system), "📤 Posting · Sheroz Aims",
"📤 Posting · Pehle Khud".

| Path | What |
|---|---|
| `brands/<brand>/caption-guide.md` | How captions are written for this brand + dated lessons |
| `brands/<brand>/log.md` | Every post: time, topic, links, why that time |
| `brands/<brand>/queue/` | Approved posts waiting for their time (`done/` after posting) |
| `work/` | Video copies in the cloud container (never committed) |

Permissions (user, 2026-12-02, permanent): read all systems; take the final video from the editing
system; ask the brand's Analytics chat for the posting time. Everything else in another system
needs the user's approval first.
