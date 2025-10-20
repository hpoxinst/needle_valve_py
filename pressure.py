"""
Simple example of a TCP client that communicates with the
DECS<->VISA socket server
"""
import sys
import time

# import the PyVISA library
import pyvisa as visa

# import some settings - to save looking them up
from visa.decs_visa_tools.decs_visa_settings import SHUTDOWN
from visa.decs_visa_tools.decs_visa_settings import READ_DELIM
from visa.decs_visa_tools.decs_visa_settings import WRITE_DELIM
from visa.decs_visa_tools.decs_visa_settings import HOST
from visa.decs_visa_tools.decs_visa_settings import PORT

class pressure:
    def __init__(self):
        """
        The main TCP/IP client 
        """
        # set the resource manager to use the PyVISA-py backend
        try:
            self.rm = visa.ResourceManager('@py')
        except (ModuleNotFoundError, ValueError) as e:
            print(e)
            # perhaps pyvisa-py isn't installed correctly
            sys.exit(1)
            # define the connection parameters for the socket server

        # NB the correct address and port are required
        decs_visa_server_ip = HOST
        decs_visa_server_port = PORT

        # generate the server connection string
        pyvisa_connection = f"TCPIP0::{decs_visa_server_ip}::{decs_visa_server_port}::SOCKET"

        # define the connection, and configure
        self.decs_visa = self.rm.open_resource(pyvisa_connection)

        # Note: When running on Windows, outputs from DECS<->VISA are stored in a decs_visa.log file which will be created in your working directory.
        # Check this file if connection between DECS<->VISA and oi.DECS is not established.

        self.decs_visa.read_termination = WRITE_DELIM # server write == client read
        self.decs_visa.write_termination = READ_DELIM # server read == client write
        self.decs_visa.chunk_size = 204800
        self.decs_visa.timeout = 10000

        get_idn = "*IDN?"
        try:
            print(f'{get_idn} => {self.decs_visa.query(get_idn)}')
        except (ConnectionRefusedError, BrokenPipeError) as e:
            print(e)
            print(f"Failed to communicate with server: {pyvisa_connection}")
            print("Is DECS<->VISA running?  Are the server details correct?")
            sys.exit(1)
        except visa.errors.VisaIOError as e:
            print(e)
            print("Server connection established, but no reply.")
            print("Was the WAMP connection established by DECS<->VISA?")
            print("Is the server already in use from another connection?")
            sys.exit(1)

    def get_pressure(self):
        return self.decs_visa.query("get_C-PG901")
        
if __name__=='__main__':
    test = pressure()
    print(f"result [{test.get_pressure()}]")