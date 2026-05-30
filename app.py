import os
from flask import Flask, render_template, request, redirect, url_for
from tts_app import get_available_voices, generate_speech, validate_text

app = Flask(__name__)
AUDIO_FOLDER = os.path.join(app.static_folder, "audio")


@app.route("/", methods=["GET", "POST"])
def index():
    voices = get_available_voices()
    error = None
    audio_file = None
    backend = None
    audio_type = None
    form_data = {
        "text": "Hello, this is a sample text-to-speech conversion.",
        "voice": voices[0]["id"] if voices else "",
        "rate": 150,
        "volume": 1.0,
    }

    if request.method == "POST":
        form_data["text"] = request.form.get("text", "")
        form_data["voice"] = request.form.get("voice", "")
        form_data["rate"] = int(request.form.get("rate", 150))
        form_data["volume"] = float(request.form.get("volume", 1.0))

        try:
            validate_text(form_data["text"])
            audio_file, backend = generate_speech(
                form_data["text"],
                form_data["voice"],
                form_data["rate"],
                form_data["volume"],
                AUDIO_FOLDER,
            )
            audio_type = "audio/mpeg" if audio_file.lower().endswith(".mp3") else "audio/wav"
        except ValueError as exc:
            error = str(exc)

    return render_template(
        "index.html",
        voices=voices,
        error=error,
        audio_file=audio_file,
        backend=backend,
        audio_type=audio_type,
        form_data=form_data,
    )


if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)
