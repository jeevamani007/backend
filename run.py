import uvicorn
import socket

def find_free_port(default_port=8000):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        s.bind(("127.0.0.1", default_port))
        port = default_port
    except OSError:
        s.bind(("127.0.0.1", 0))  # OS assigns a free port
        port = s.getsockname()[1]
    s.close()
    return port

if __name__ == "__main__":
    port = find_free_port(8000)
    print(f"Starting Jeeva's Gemini Chat Bot on port {port}...")
    print(f"Open your browser and go to: http://127.0.0.1:{port}")
    print("Press Ctrl+C to stop the server")

    uvicorn.run("main:app", host="127.0.0.1", port=port, reload=True)
