import serial
import numpy as np

class rpt200:
    def __init__(self, address:int):
        self.address = address
        self.serial = serial.Serial('COM5', 9600, timeout=1)

    def pressure_value_converted(self,val,id_val):
        if (val[:8])==id_val:
                val=(val[8:])
                data_length=int(val[:2])
                val=val[2:]
                val=val[:data_length]
                mantissa=float(val[:4])
                exponent=(float(val[4:])-20)
                val=(mantissa/1000)*(10**(exponent))
                val ="{:.3e}".format(val)
                return val

    def get_checksum(self, string:str):
        j=0
        for i in string:
            k=ord(i)
            #print(k)
            j+=k
        return(j%256)

    def get_pressure(self, command_number:int=740):
        self.serial.open()
        #ser.write(b'?\n')
        #print(ser.read_all())
        command=f'{self.address:03d}00{command_number:03d}02=?'
        checksum=self.get_checksum(command)
        command=f'{command}{checksum}\r'
        self.serial.write(command.encode('utf-8'))
        Gauge1_val=str(self.serial.read_until(b'\r'), 'utf-8')
        print(Gauge1_val)
        Gauge1_val=self.pressure_value_converted(Gauge1_val,f'{self.address:03d}10{command_number:03d}')
        self.serial.close()
        return Gauge1_val

        