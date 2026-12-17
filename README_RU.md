# AI MONEY LAB — Telegram publisher starter

This is a starter publisher, not a fully autonomous AI content generator yet.
It publishes bilingual posts from `content.json` to your public channel.

## Your current configuration
- Channel: `@AI_Mone_Lab` (from the link you supplied: https://t.me/AI_Mone_Lab)
- Bot username: `@AI_Money_Lab_Publisher_bot`
- Time zone: `Europe/Helsinki`
- Planned slots: 09:00, 14:00, 19:00 local time

## Security
Never put the Telegram bot token in source code, chat messages, screenshots, or `content.json`.
Store it only as a GitHub Actions repository secret named `TELEGRAM_BOT_TOKEN`.
Set repository variable `TELEGRAM_CHANNEL` to `@AI_Mone_Lab` (or keep the default).

## Setup
1. Create a private GitHub repository and upload these files.
2. In repository Settings → Secrets and variables → Actions, add:
   - Secret `TELEGRAM_BOT_TOKEN`: your BotFather token.
   - Variable `TELEGRAM_CHANNEL`: `@AI_Mone_Lab`.
3. Ensure the bot is an administrator of the channel with permission to post messages.
4. In Settings → Actions → General, allow read and write permissions for workflow actions.
5. The included workflow runs at 06:00, 11:00 and 16:00 UTC, which match 09:00, 14:00 and 19:00 in Helsinki during Finnish summer time (UTC+3). During winter time (UTC+2), change the cron hours to 07:00, 12:00 and 17:00 UTC.
6. Run the workflow manually once with `DRY_RUN=true` (default) to test without posting.
7. For actual publishing, run manually with `DRY_RUN=false`, or change the scheduled workflow environment to `DRY_RUN=false` after reviewing the test output.

## Important limitations
- GitHub scheduled workflows are not guaranteed to start at the exact minute.
- This starter rotates a small fixed content queue; it does not yet generate fresh AI posts or verify live news.
- Do not enable unattended publishing until you have reviewed the sample posts and tested the channel.
- Add a content review and fact-checking stage before connecting any AI text-generation API.
