import socket, re
write_termination='\n'
def read_itc(ip='172.16.133.51',port=7020,command='READ:DEV:DB5.P1:PRES:SIG:PRES'):
    port=int(port)
    command=command+write_termination
    data='NAK'
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(1)
        s.connect((ip, port))
        s.sendall(command.encode('utf-8'))
        data=s.recv(1024).decode('utf-8')
        data=data.split(sep=':')[-1]
        data=re.sub(r'[a-zA-Z\n]','',data)
        s.close()  
    except:
        print('server not found')
    return data