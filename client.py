import socket
import time

HOST = '127.0.0.1'  # same as server
PORT = 5000
TIMEOUT = 2.0       # seconds to wait for ACK
MAX_RETRIES = 5     # retransmissions

def send_with_retry(sock, seq, msg):
    payload = f"{seq}|{msg}\n".encode('utf-8')
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            print(f"[CLIENT] Sending seq={seq}, attempt={attempt}")
            sock.sendall(payload)
            sock.settimeout(TIMEOUT)
            data = sock.recv(1024)
            if not data:
                print("[CLIENT] No data, server closed connection?")
                return False
            text = data.decode('utf-8').strip()
            if text.startswith("ACK|"):
                ack_seq = int(text.split("|", 1)[1])
                if ack_seq == seq:
                    print(f"[CLIENT] Received ACK for seq={seq}")
                    return True
                else:
                    print(f"[CLIENT] Got ACK for wrong seq ({ack_seq}), expected {seq}")
        except socket.timeout:
            print(f"[CLIENT] Timeout waiting for ACK for seq={seq}, retrying...")
        except Exception as e:
            print(f"[CLIENT] Error: {e}")
            return False
    print(f"[CLIENT] Failed to deliver message seq={seq} after {MAX_RETRIES} attempts.")
    return False

def run_client():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        print(f"[CLIENT] Connecting to {HOST}:{PORT} ...")
        s.connect((HOST, PORT))
        print("[CLIENT] Connected. Type messages, or 'quit' to exit.")
        seq = 1
        while True:
            try:
                msg = input("You: ")
            except EOFError:
                break
            if not msg:
                continue
            if msg.lower() in ("quit", "exit"):
                print("[CLIENT] Bye!")
                break
            delivered = send_with_retry(s, seq, msg)
            if delivered:
                seq += 1
            else:
                print("[CLIENT] Moving on to next message.")
                seq += 1

if __name__ == '__main__':
    run_client()
