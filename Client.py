import socket,sys, threading
from Server import control

def client(ip='localhost',port=9888):
    #commands-> SET_PRESSURE:18; 
    #           SET_PID_P:1;
    #           SET_PID_I:1;
    #           SET_PID_D:0;
    port=int(port)
    while True:
        command=input('Send command:\n')
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(1)
            print('connecting')
            s.connect((ip, port))
            data=s.recv(1024).decode('utf-8')
            print(data)
            if data=='server_connected':
                s.sendall(command.encode('utf-8'))
                data=s.recv(1024).decode('utf-8')
                print(data)
                s.close()  
        except:
            print('server not found')
            
        if command.upper()=='STOP':
            print(command.upper())
            sys.exit()

def server(ip='localhost',port=9876):
    srvr=control(ip,port)
    srvr.run()

ip='localhost'
port='9656'
a= threading.Thread(target=client,args=(ip,port))
b= threading.Thread(target=server,args=(ip,port))

threads=[a,b]

for thread in threads:
    thread.daemon=True
for thread in threads:
    thread.start()
for thread in threads:
    thread.join()