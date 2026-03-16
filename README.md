# Screenshot to Task Tool ⚡

Upload any screenshot and AI instantly extracts every action item from it.

## How it works
1. Upload a screenshot (WhatsApp, email, whiteboard, document)
2. Image is converted to base64 and sent to Groq vision AI
3. AI reads the image and extracts all tasks as structured JSON
4. Tasks are saved to Supabase and displayed as a numbered list

## Tech Stack
- **Flask** — Python web server
- **Groq Vision API** — Llama 4 Scout multimodal model
- **Supabase** — cloud database
- **HTML/CSS/JS** — frontend with file upload and preview

## Setup
1. Clone this repo
2. Install dependencies:
```
   pip install flask groq supabase python-dotenv pillow
```
3. Create a `.env` file:
```
   GROQ_API_KEY=your-key
   SUPABASE_URL=your-url
   SUPABASE_KEY=your-key
```
4. Run: `python app.py`
5. Open browser at `http://127.0.0.1:5000`

## What I Learned
- Multimodal AI — sending images to vision models
- Base64 encoding — converting binary files to text
- File uploads in Flask using request.files
- FormData in JavaScript for sending files
- Data URLs for image previews in the browser