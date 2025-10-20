from serial import Serial
import time
def measure_pressure_MKS(port='COM6', baudrate=115200,command='@253PR4?'):
        connection=Serial(port,baudrate)
        connection.close()
        connection.open()
        command=f'{command}'
        connection.write((command+';FF').encode('utf-8'))
        data=connection.read_until(b';FF')
        data=data.decode('utf-8')
        #print(data)
        data=data.replace(';FF','')
        if 'ACK' in data:
            data=data.split(sep='ACK')
            data= f'{data[-1]}'
        else:
            data= 'NAK'
        connection.close()
        return data
if __name__=='__main__':
     print(measure_pressure_MKS('@253PR2?'))