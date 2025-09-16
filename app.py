from flask import Flask, render_template, request, send_file, jsonify, url_for
import wikipedia
from KokoroTTSApp import KokoroTTSApp
from filters import create_karaoke_subtitle_filter
import tempfile
import numpy as np
import soundfile as sf
import os
from pathlib import Path
import io
#from moviepy import VideoFileClip, AudioFileClip
import ffmpeg
import subprocess
import hashlib
import glob
import time


app = Flask(__name__)
tts = KokoroTTSApp(lang_code='a')

temp_files = {}

@app.route('/', methods = ["GET", "POST"])
def get_text():
    cleanup_keep_recent(keep_count=3)
    result = None
    video_path = None
    if request.method == 'POST':
        topic = request.form.get('topic')
        print(f"DEBUG: Received topic = '{topic}'")  # Add this line
        if topic:
            result = f"Searched for topic: {topic}\n"
            '''
            cleanup wiki function later
            '''
            try:
                summary = wikipedia.summary(topic, sentences = 5, auto_suggest=False)
                print(f"DEBUG: Found exact match for '{topic}'")
            except wikipedia.exceptions.PageError:
                try:
                    # If exact fails, try with auto-suggest
                    summary = wikipedia.summary(topic, sentences=5, auto_suggest=True)
                    print(f"DEBUG: Used auto-suggest for '{topic}'")
                except wikipedia.exceptions.PageError:
                    summary = f"Error: Page for '{topic}' not found."
            except wikipedia.exceptions.DisambiguationError as e:
                summary = f"Disambiguation Error: Please be more specific. Try one of these: {e.options[:5]}"
            except Exception as e:
                summary = f"Error retrieving summary: {str(e)}"
                print(f"DEBUG: Exception occurred: {e}")

            summary = summary[:400] #####################################
            result += summary
            print(f"DEBUG: Summary = '{summary}'")  # Add this line
            #summary = "don't tap the glass" ######################
            
            start = time.time()
            #audio_data = tts.generate_audio_data(summary, voice='af_heart', speed=1.0) #uncomment this to revert
            # Generate audio WITH word timings
            audio_data, word_timings = tts.generate_audio_with_word_timings(
                summary, voice='af_heart', speed=1.0
            )
            end = time.time()
            print(f"[INFO] TTS generation time: {end - start:.2f} seconds")
            if audio_data.size > 0:
                duration = audio_data.shape[0] / tts.sample_rate
                print(f"[INFO] Generated audio: {duration:.2f} seconds") # helpful for debugging

                

                topic_hash = hashlib.md5(topic.encode()).hexdigest()[:8]
                output_filename = f'video_{topic_hash}.mp4'
                output_path = f'static/{output_filename}'

                background_video_path = 'static/background.mp4'
                start = time.time()
                combine_audio_video_pipe(audio_data, tts.sample_rate, background_video_path, output_path, word_timings, summary)
                end = time.time()
                print(f"[INFO] Video generation time: {end - start:.2f} seconds")
                video_path = url_for('static', filename=output_filename)
            else:
                result += "\n[ERROR] No audio generated."

    
    return render_template('index.html', result=result, video_path=video_path)


def combine_audio_video_pipe(audio_data, tts_sample_rate, background_video_path, output_path, word_timings, text):
    '''
    Fastest using pipes (no temporary files).
    '''
    if not output_path.lower().endswith(('.mp4', '.mov', '.avi', '.mkv')):
        output_path += '.mp4'
    
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    # Create subtitle filter
    subtitle_filter = create_karaoke_subtitle_filter(word_timings, text)
    
    # Pipe audio directly to FFmpeg
    cmd = [
        'ffmpeg', '-y',
        '-i', background_video_path,
        '-f', 's16le',               # Raw PCM format
        '-ar', str(tts_sample_rate), # Sample rate
        '-ac', '1',                  # Mono
        '-i', 'pipe:0',              # Read from stdin

        '-vf', f'scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,{subtitle_filter}', #if the background video is cropped beforehand, remove this

        '-c:v', 'libx264',   #'-c:v', 'copy', ; # if the background video is cropped beforehand, use 'copy'
        '-c:a', 'aac',
        '-b:a', '64k',
        '-preset', 'ultrafast', #'ultrafast', 'faster', 'fast', 'medium', 'slow', 'slower', 'veryslow'
        '-shortest',
        '-movflags', '+faststart',
        output_path
    ]
    
    # Convert audio to bytes
    audio_bytes = (audio_data * 32767).astype(np.int16).tobytes()
    
    # Run FFmpeg with piped input
    process = subprocess.Popen(cmd, stdin=subprocess.PIPE, 
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    stdout, stderr = process.communicate(input=audio_bytes)
    
    if process.returncode != 0:
        raise RuntimeError(f"FFmpeg failed: {stderr.decode()}")
    
def combine_audio_video_pipe_with_subtitles(audio_data, tts_sample_rate, background_video_path, 
                                           output_path, word_timings, full_text):
    """Pipe method with karaoke subtitles"""
    if not output_path.lower().endswith('.mp4'):
        output_path += '.mp4'
    
    #os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    # Create subtitle filter
    subtitle_filter = create_karaoke_subtitle_filter(word_timings, full_text)
    
    cmd = [
        'ffmpeg', '-y',
        '-i', background_video_path,
        '-f', 's16le', '-ar', str(tts_sample_rate), '-ac', '1',
        '-i', 'pipe:0',
        
        # Add subtitles to video filter
        '-vf', f'scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,{subtitle_filter}',
        
        '-c:v', 'libx264',  # Need to re-encode for subtitles
        '-c:a', 'aac', '-b:a', '64k',
        '-preset', 'fast',
        '-shortest',
        output_path
    ]
    
    audio_bytes = (audio_data * 32767).astype(np.int16).tobytes()
    
    process = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    stdout, stderr = process.communicate(input=audio_bytes)
    
    if process.returncode != 0:
        raise RuntimeError(f"FFmpeg failed: {stderr.decode()}")
    



    
def cleanup_keep_recent(keep_count=3):
    """Keep only the most recent N videos"""
    video_files = glob.glob('static/video_*.mp4')
    
    if len(video_files) <= keep_count:
        return  # Not enough files to clean up
    
    # Sort by modification time (newest first)
    video_files.sort(key=lambda x: os.path.getmtime(x), reverse=True)
    
    # Remove older files
    files_to_remove = video_files[keep_count:]
    for file_path in files_to_remove:
        try:
            os.remove(file_path)
            print(f"[INFO] Removed old video: {file_path}")
        except Exception as e:
            print(f"[WARNING] Could not remove {file_path}: {e}")


@app.route('/audio/<filename>')
def get_audio(filename):
    file_path = temp_files.get(filename)
    if file_path and os.path.exists(file_path):
        response = send_file(file_path, mimetype='audio/wav', as_attachment=False, download_name=filename)

        #os.remove(file_path)
        #del temp_files[filename]
        return response
    else:
        return jsonify({"error": "File not found"}), 404

@app.route('/robots.txt')
def robots_txt():
    return send_file('static/robots.txt', mimetype='text/plain')

@app.route('/sitemap.xml')
def sitemap():
    # Simple sitemap for SEO
    sitemap_content = '''<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
    <url>
        <loc>https://yourdomain.com/</loc>
        <lastmod>2024-01-01</lastmod>
        <changefreq>daily</changefreq>
        <priority>1.0</priority>
    </url>
</urlset>'''
    return sitemap_content, 200, {'Content-Type': 'application/xml'}

if __name__ == '__main__':
    app.run(debug=True)
    #app.run()