from __future__ import annotations
import logging
import urllib.request
import json
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import NoTranscriptFound, TranscriptsDisabled
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from config import CHUNK_SIZE, CHUNK_OVERLAP

logger = logging.getLogger(__name__)


def fetch_video_title(video_id: str) -> str:
    """Fetches the video title using YouTube's free oEmbed API."""
    try:
        url = f"https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v={video_id}&format=json"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = json.loads(resp.read().decode())
            return data.get("title", "Unknown Video")
    except Exception as e:
        logger.warning(f"Could not fetch video title: {e}")
        return "YouTube Video"

def fetch_transcript(video_id: str) -> str:
    logger.info(f"Fetching transcript for video: {video_id}")
    try:
        ytt_api = YouTubeTranscriptApi()
        # Try English first, then Hindi, then Hinglish
        transcript_list = ytt_api.fetch(video_id, languages=["en", "hi", "hi-Latn"])
        # v1.2.4 returns FetchedTranscript with snippet objects that have .text attribute
        transcript = " ".join(snippet.text for snippet in transcript_list)
        return transcript
    except TranscriptsDisabled:
        raise ValueError(f"Transcripts disabled for {video_id}")
    except NoTranscriptFound:
        raise ValueError(f"No transcript found for {video_id}")
    except Exception as e:
        raise ConnectionError(f"Failed to fetch transcript: {str(e)}")

def chunk_transcript(text: str) -> list[Document]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    return splitter.create_documents([text])
