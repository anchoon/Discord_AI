import logging
import discord
from config import DISCORD_BOT_TOKEN, LOGS_DIR, OLLAMA_MODEL, UPLOADS_DIR
from core.agent import AIAgent

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.FileHandler(LOGS_DIR / "bot.log", encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger("discord_ai")

intents = discord.Intents.default()
intents.message_content = True

client = discord.Client(intents=intents)
agent = AIAgent()


async def send_chunked(channel: discord.abc.Messageable, text: str) -> None:
    if not text:
        text = "(응답 내용이 비어 있습니다.)"
    for i in range(0, len(text), 1900):
        await channel.send(text[i : i + 1900])


@client.event
async def on_ready():
    logger.info(f"디스코드 봇 로그인 완료: {client.user} (모델: {OLLAMA_MODEL})")


@client.event
async def on_message(message: discord.Message):
    if message.author.bot:
        return

    content = message.content.strip()

    # 첨부파일이 있으면 uploads/ 폴더에 저장
    saved_files = []
    for att in message.attachments:
        save_path = UPLOADS_DIR / att.filename
        await att.save(save_path)
        saved_files.append(f"uploads/{att.filename}")

    if saved_files:
        file_note = "\n[첨부 파일 저장됨: " + ", ".join(saved_files) + "]"
        content = (content + file_note).strip()

    if not content:
        return

    # 대화 초기화 명령어
    if content == "!초기화":
        agent.memory.clear(message.channel.id)
        await message.channel.send("이 채널의 대화 기억을 초기화했습니다.")
        return

    async with message.channel.typing():
        try:
            response = agent.handle_message(message.channel.id, content)
            await send_chunked(message.channel, response)
        except Exception as e:
            logger.exception("메시지 처리 중 오류 발생")
            await message.channel.send(f"처리 중 오류가 발생했습니다: {e}")


if __name__ == "__main__":
    if not DISCORD_BOT_TOKEN:
        raise ValueError(".env 파일에 DISCORD_BOT_TOKEN을 설정해주세요.")
    client.run(DISCORD_BOT_TOKEN)