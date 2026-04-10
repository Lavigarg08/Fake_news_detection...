import os
import requests
import subprocess
from analyzer import analyze_text  # tumhare existing analyzer function

# Step 1: Download video from URL
def download_video(video_url, output_file="temp_video.mp4"):
    response = requests.get(video_url, stream=True)
    with open(output_file, "wb") as f:
        for chunk in response.iter_content(chunk_size=1024):
            if chunk:
                f.write(chunk)
    return output_file

# Step 2: Extract audio from video
def extract_audio(video_file, audio_file="temp_audio.wav"):
    command = f"ffmpeg -i {video_file} -vn -acodec pcm_s16le -ar 16000 -ac 1 {audio_file}"
    subprocess.call(command, shell=True)
    return audio_file

# Step 3: Convert audio to text (using OpenAI Whisper or Google Speech-to-Text)
import speech_recognition as sr

def audio_to_text(audio_file):
    recognizer = sr.Recognizer()
    with sr.AudioFile(audio_file) as source:
        audio_data = recognizer.record(source)
        text = recognizer.recognize_google(audio_data)  # Google Speech API
    return text

# Step 4: Pass transcript to analyzer
def video_to_trust_score(video_url):
    video_file = download_video(video_url)
    audio_file = extract_audio(video_file)
    transcript = audio_to_text(audio_file)
    score = analyze_text(transcript)  # tumhara existing trust score function
    return score

# Example usage
if __name__ == "__main__":
    url = "https://example.com/sample_video.mp4"
    trust_score = video_to_trust_score(url)
    print("Trust Score:", trust_score)