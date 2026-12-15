import socket
import threading
import sys
import os
import time
import uuid
import subprocess
import platform
from datetime import datetime

# --- CONFIGURATION ---
TOOL_NAME = "MMSSEC X PHANTOM TEAM - REAL-TCP INFILTRATOR"
VERSION = "v9.0.0 [NO SIMULATION]"
AUTHOR = "Phantom Team"
DEFAULT_PORT = 4444
TIMEOUT = 5

# Colors
RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
CYAN = "\033[96m"
WHITE = "\033[97m"
RESET = "\033[0m"
BOLD = "\033[1m"

def clear_screen():
    os.system('clear' if os.name != 'nt' else 'cls')

def print_banner():
    banner_art = f"""
   _____ __  _______   ____     _______ _     _______ __    
  / ____|  \\/  ____| |  _ \\   |__   __(_) |   |__   __|  \\   
 | |  | |\\  /| |__ | | |_) |     | |   _| |_____| | | |\\ |  
 | |  | | || ||  __|| |  _<'     | |  | |_| |__ | | | || |_ 
 | |__| | || || |___| | | \\ \\    | |  | (_) |  | | | || |_ 
  \\_____|_/_|_\\\\_____|_|  \\_\\    |_|   \\___/   |_| |_| \\__|
                                                        
{WHITE}      {BOLD}{TOOL_NAME}{RESET}
{BLUE}      {VERSION} | {AUTHOR}{RESET}
{CYAN}________________________________________________________
{RESET}
    """
    print(banner_art)

def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "Unknown"

class BlackHatRAT:
    def __init__(self):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.settimeout(TIMEOUT)
        self.connected = False
        self.target_ip = ""
        self.target_port = DEFAULT_PORT
        self.session_id = str(uuid.uuid4())[:8]

    def connect_to_target(self, ip, port):
        """Real TCP Connection to Target"""
        clear_screen()
        print_banner()
        print(f"{CYAN}[*] Initiating Handshake with {ip}:{port}...{RESET}")
        
        try:
            self.sock.connect((ip, port))
            self.connected = True
            self.target_ip = ip
            self.target_port = port
            print(f"{GREEN}[+] Connected to {ip}:{port}{RESET}")
            print(f"{BLUE}[!] Session ID: {self.session_id}{RESET}")
            print(f"{YELLOW}[>] Type 'exit' to disconnect.{RESET}")
            return True
        except socket.timeout:
            print(f"{RED}[-] Connection Timed Out to {ip}:{port}{RESET}")
            return False
        except ConnectionRefusedError:
            print(f"{RED}[-] Connection Refused by {ip}:{port}{RESET}")
            return False
        except Exception as e:
            print(f"{RED}[-] Error: {e}{RESET}")
            return False

    def send_command(self, cmd):
        """Send real data over the socket"""
        if not self.connected:
            print(f"{RED}[-] Not connected!{RESET}")
            return

        # Send command
        self.sock.sendall(cmd.encode('utf-8'))
        
        # Receive response
        try:
            response = b""
            while True:
                data = self.sock.recv(4096)
                if not data:
                    break
                response += data
                if len(data) < 4096:
                    break
            
            if response:
                print(f"{WHITE}{response.decode('utf-8', errors='ignore')}{RESET}")
            else:
                print(f"{YELLOW}[*] No response from target.{RESET}")
        except socket.timeout:
            print(f"{RED}[-] Response Timeout{RESET}")
        except Exception as e:
            print(f"{RED}[-] Read Error: {e}{RESET}")

    def interactive_shell(self):
        """Main Loop"""
        while self.connected:
            try:
                cmd = input(f"{CYAN}{self.session_id}@phantom:{WHITE}> {RESET}")
                if cmd.lower() == 'exit':
                    self.disconnect()
                    break
                elif cmd.strip():
                    self.send_command(cmd)
            except KeyboardInterrupt:
                print(f"\n{YELLOW}[*] Interrupted. Disconnecting...{RESET}")
                self.disconnect()
                break
            except Exception as e:
                print(f"{RED}[-] Shell Error: {e}{RESET}")
                self.connected = False

    def disconnect(self):
        if self.connected:
            try:
                self.sock.close()
            except:
                pass
            self.connected = False
            print(f"{RED}[-] Disconnected from {self.target_ip}:{self.target_port}{RESET}")

def main():
    clear_screen()
    print_banner()
    
    # Get Target IP
    target_ip = input(f"{YELLOW}Enter Target IP: {RESET}")
    if not target_ip:
        target_ip = "127.0.0.1"
    
    # Get Port
    try:
        target_port = int(input(f"{YELLOW}Enter Target Port [{DEFAULT_PORT}]: {RESET}") or DEFAULT_PORT)
    except ValueError:
        target_port = DEFAULT_PORT

    rat = BlackHatRAT()
    if rat.connect_to_target(target_ip, target_port):
        rat.interactive_shell()
    else:
        print(f"{RED}[-] Could not establish connection.{RESET}")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"{RED}[-] Fatal Error: {e}{RESET}")
        sys.exit(1)
