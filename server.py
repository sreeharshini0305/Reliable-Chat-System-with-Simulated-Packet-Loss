import socket
import random

HOST = '127.0.0.1'  # localhost
PORT = 5000         # any free port

def run_server():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((HOST, PORT))
        s.listen(1)
        print(f"[SERVER] Listening on {HOST}:{PORT} ...")
        conn, addr = s.accept()
        with conn:
            print(f"[SERVER] Connected by {addr}")
            seen_seqs = set()
            while True:
                data = conn.recv(1024)
                if not data:
                    print("[SERVER] Client disconnected.")
                    break
                try:
                    text = data.decode('utf-8').strip()
                    seq_str, msg = text.split("|", 1)
                    seq = int(seq_str)
                except Exception as e:
                    print(f"[SERVER] Bad data: {data!r} ({e})")
                    continue

                if seq in seen_seqs:
                    print(f"[SERVER] Duplicate message seq={seq}, resending ACK.")
                else:
                    print(f"[SERVER] Received seq={seq}, message='{msg}' from {addr}")
                    seen_seqs.add(seq)

                # Simulate unreliable network by randomly 'dropping' ACKs
                if random.random() < 0.3:
                    print(f"[SERVER] Simulating lost ACK for seq={seq}")
                    continue

                ack = f"ACK|{seq}\n".encode('utf-8')
                conn.sendall(ack)
                print(f"[SERVER] Sent ACK for seq={seq}")

if __name__ == '__main__':
    run_server()
