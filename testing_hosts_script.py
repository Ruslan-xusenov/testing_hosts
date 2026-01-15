# main.py (Yaxshilangan versiya - ARP + TCP SYN)
import subprocess
import socket
import threading
from concurrent.futures import ThreadPoolExecutor
import ipaddress
import os
import platform

def arp_scan(network):
    """ARP scan - eng tez va ishonchli LAN skaneri"""
    print("🔥 ARP scan boshlandi (eng kuchli usul)...")
    
    if platform.system().lower() == 'windows':
        result = subprocess.getoutput('arp -a')
        ips = []
        for line in result.splitlines():
            if '.' in line:
                parts = line.split()
                if len(parts) > 1 and '.' in parts[0]:
                    ips.append(parts[0].strip('()'))
        return ips
    else:
        try:
            result = subprocess.getoutput(f"sudo arp-scan --localnet")
            ips = [line.split()[0] for line in result.splitlines() 
                   if line.startswith(('192.168.', '10.', '172.'))]
            return ips
        except:
            result = subprocess.getoutput('arp -a')
            ips = []
            for line in result.splitlines():
                parts = line.split()
                if len(parts) > 1 and '.' in parts[0]:
                    ips.append(parts[0])
            return ips

def tcp_syn_scan(ip, ports=[80,443,22,445,3389,8080]):
    """TCP SYN scan (ping o'rniga)"""
    open_ports = []
    for port in ports:
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(0.3)
            sock.setsockopt(socket.SOL_IP, socket.IPPROTO_IP, 1)
            result = sock.connect_ex((str(ip), port))
            if result == 0:
                open_ports.append(port)
            sock.close()
        except:
            pass
    return open_ports

def nmap_quick_scan(network):
    """Nmap bilan tezkor skan (eng professional)"""
    try:
        cmd = f"nmap -sn {network} --min-rate 1000"
        print(f"🚀 Nmap scan: {cmd}")
        result = subprocess.run(cmd.split(), capture_output=True, text=True, timeout=30)
        print(result.stdout)
        return True
    except:
        print("❌ Nmap topilmadi. 'sudo apt install nmap' qiling")
        return False

def get_network_interfaces():
    """Barcha network interfacelarni ko'rsatadi"""
    print("\n📡 Sizning interfacelaringiz:")
    if platform.system().lower() == 'windows':
        result = subprocess.getoutput('ipconfig')
    else:
        result = subprocess.getoutput('ip a | grep inet')
    print(result[:500] + "...")

def full_network_scan():
    """To'liq skan"""
    get_network_interfaces()
    
    network = "192.168.1.0/24"
    active_hosts = arp_scan(network)
    
    print(f"\n🎯 ARP orqali {len(active_hosts)} ta host topildi:")
    for ip in active_hosts[:10]:
        print(f"  ✅ {ip}")
    
    if active_hosts:
        print("\n🔌 Port scan...")
        with ThreadPoolExecutor(max_workers=20) as executor:
            futures = {executor.submit(tcp_syn_scan, ip): ip for ip in active_hosts[:5]}
            for future in futures:
                ip = futures[future]
                ports = future.result()
                if ports:
                    print(f"  {ip}: {ports}")
    
    print(f"\n💡 Professional uchun: nmap -sP {network}")

if __name__ == "__main__":
    print("🛡️ Advanced Network Scanner v2.0")
    full_network_scan()