def create_karaoke_subtitle_filter(word_timings, full_text):
    """Create karaoke-style highlighting where current word lights up"""
    filters = []
    
    
    safe_text = []

    
    for word, start_time, end_time in word_timings:
        # Skip punctuation
        if word in ['.', ',', '!', '?', ';', ':']:
            continue
            
        safe_word = escape_for_ffmpeg_text(word) if word else ''
        safe_text.append(safe_word)
        


        
        # Yellow highlighted version
        print("DEBUG: safe_word =", safe_word)
        print("DEBUG:length of safe_word =", len(safe_word))
        if safe_word == " ":
            continue
        else:
            highlight_filter = (
                f"drawtext=text='{safe_word}'"
                f":fontfile=/System/Library/Fonts/Helvetica.ttc"
                f":fontsize=120"
                f":fontcolor=black"
                f":box=1"
                f":boxcolor=white@0.8" 
                f":borderw=3"
                f":bordercolor=black"
                f":x=(w-text_w)/2"
                f":y=h/2"
                f":enable='between(t,{start_time:.3f},{end_time:.3f})'"
            )
            filters.append(highlight_filter)

        # Update pixel offset: width of word + space
        #current_offset += len(word) * avg_char_width + spacing
        print("DEBUG: Original word =", repr(word))
        print("DEBUG: Escaped word =", repr(safe_word))
    final_filter = ",".join(filters)
    print("DEBUG: Full filter string =", repr(final_filter))
    return final_filter


def escape_for_ffmpeg_text(text):
    """Escape characters for FFmpeg drawtext filter (safe for direct piping)."""
    return (
        text.replace('\\', '\\\\')  # Escape backslashes first
            .replace("'", "") ### change later to support apostrophes
            .replace(':', '\\:')
            .replace(',', '\\,')
            .replace('[', '\\[')
            .replace(']', '\\]')
            .replace('(', '\\(')
            .replace(')', '\\)')
            .replace('%', '\\%')
            .replace('$', '\\$')
            .replace(';', '\\;')
            .replace('#', '\\#')
            .replace('=', '\\=')
            .replace('\n', '\\n')
    )