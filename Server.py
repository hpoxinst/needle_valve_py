import socket, threading,sys,time,re, numpy as np,sys,time, os
sys.path.append('D:/lakeshore_346_data')
from Trinamic import Trinamic_PD42
from pressure import pressure
motor = Trinamic_PD42.motor_driver("COM23",9600)

class control:
    def __init__(self, ip='localhost',port=9876, angle_limit=-180, number_of_error_terms=100):
        self.angle_limit=angle_limit
        self.ip=ip
        self.number_of_error_terms=number_of_error_terms
        #self.error_array=np.zeros(self.number_of_error_terms)
        #self.index=0
        self.error_sum=0
        self.previous_error=None
        self.port=int(port)
        #subprocess.Popen(args=[sys.executable,'C:/Users/MyAdmin/Desktop/PROGRAMS/lakeshore346/live_graph_plot.py', self.ip, self.port+1], creationflags=subprocess.CREATE_NEW_CONSOLE)
        self.save_data_file='data.txt'
        self.settings={'SET_PRESSURE':4.5, 'SET_PID_P':0.2, 'SET_PID_I':0.001, 'SET_PID_D':0,'SET_PID_SUMMATION_POINTS':2000, 'SET_I_BAND_PRESSURE':0.1, 'LOOP_TIME':0, 'SET_DEAD_BAND_ANGLE':0}
        motor.set_zero()
        self.time_=time.time()
        #motor.move_instruction(target_angle=self.angle_limit)
    
    @staticmethod
    def check_float(data:str):
        data=data.strip()
        if (len(re.findall('[.]',data)) in [0,1]) and (len(re.findall('[0-9.]',data))==len(data)):
            return float(data)
        else:
            return None

    def file_operation(self, file,string, mode='w'):
        file=f'{sys.path[0]}\\{file}'
        with open(file, mode=mode) as f:
            f.write(string)
    
    def server(self):
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        #print(socket.gethostbyaddr(socket.gethostname()))
        s.bind((self.ip,self.port))
        #s.bind((socket.gethostname(), 0))
        #a,b = s.getsockname()
        while True:
            s.listen(5)
            a,b=s.accept()
            a.sendall('server_connected'.encode('utf-8'))
            data=a.recv(1024)
            data=data.decode('utf-8')
            data=data.upper()
            if data=='STOP':
                sys.exit()
            if ':' not in data:
                a.sendall(f'wrong input :'.encode('utf-8'))
                continue
            data=data.split(':')
            if len(data)!=2:
                a.sendall(f'wrong input split'.encode('utf-8'))
                continue
            if data[0] not in self.settings.keys():
                a.sendall(f'wrong input command'.encode('utf-8'))
                continue

            value=self.check_float(data=data[1])
            if value==None:
                a.sendall(f'{data[1]} cannot be set for {data[0]} wrong input'.encode('utf-8'))
            else:
                self.settings[data[0]]=value
                a.sendall(f'{data[0]} is set to {value}'.encode('utf-8'))
                # self.error_array=np.zeros(self.number_of_error_terms)
                # self.index=0
                self.error_sum=0
                self.time_=time.time()
    
    def file_save_server(self):
        _s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        #print(socket.gethostbyaddr(socket.gethostname()))
        _s.bind((self.ip,self.port+1))
        while True:
            _s.listen(5)
            a,b=_s.accept()
            data=a.recv(1024)
            data=data.decode('utf-8')
            #if os.stat(self.save_data_file).st_size>1048576:
            self.file_operation(self.save_data_file,data, mode='a')
    
    def pressure_control(self):
        self.file_operation(self.save_data_file, 'time\tp\ti\tset_ressure\tmeasured_pressure\tcurrent_microsteps\tset_angle_change\tset_microsteps\tmoved_microsteps\tmicrostep_angle\tp_term\ti_term\td_term\n')
        index=0
        sign=''
        pg901 = pressure()
        while True:
            time.sleep(self.settings['LOOP_TIME'])
            if self.settings['SET_PRESSURE']==None:
                self.time_=time.time()
                continue
            else:
                measured_pressure=float(pg901.get_pressure())
                _time=time.time()
                dt=_time-self.time_
                self.time_=_time
                #self.file_operation(file='pressure.txt',string=f'{measured_pressure}')
                delta_p=self.settings['SET_PRESSURE']-measured_pressure
                if self.previous_error==None:
                    d_term=0
                else:
                    d_term=self.settings['SET_PID_D']*(delta_p-self.previous_error/dt)
                
                self.previous_error=delta_p

                
                if delta_p<0:
                    sgn='-'
                elif delta_p>0:
                    sgn='+'
                else:
                    sgn=''
                if sign!=sgn:
                    sign=sgn
                    self.error_sum=0################################ change this
                if abs(delta_p)<self.settings['SET_I_BAND_PRESSURE']:
                    self.error_sum=0
                # self.error_array[self.index]=delta_p###################
                # self.index+=1
                # if self.index>self.number_of_error_terms-1:
                #     self.index=0
                else:
                    self.error_sum+=delta_p
                p_term=self.settings['SET_PID_P']*delta_p
                i_term=self.settings['SET_PID_I']*(self.error_sum*dt)#####################
                angle_change=-(p_term+i_term+d_term)
                current_motor_data= motor.move_instruction(get_set='get')
                current_angle=float(current_motor_data['final_pos'])*float(current_motor_data['microstep_angle'])
                set_angle=current_angle+angle_change
                
                if set_angle<self.angle_limit:
                    set_angle=self.angle_limit
                    angle_change=set_angle-current_angle
                if set_angle>0:
                    set_angle=0
                    angle_change=set_angle-current_angle
                if abs(angle_change)<self.settings['SET_DEAD_BAND_ANGLE']:
                    angle_change=0
                while True:
                    motor_data= motor.move_instruction(target_angle=angle_change, reference='relative')
                    if angle_change==0:
                        break
                    real_change=int(motor_data['final_pos'])-int(motor_data['init_pos'])
                    change_sign=np.sign([real_change,angle_change])
                    if change_sign.sum()!=0:
                        break
                                                                                    #'p,i,set_ressure,measured_pressure,current_microsteps,set_angle_change,moved_microsteps,microstep_angle,p_term,i_term
                                                                                    #{'init_pos':f'{initial_position}','final_pos':f'{final_position}','motor_limit':f'{stop}', 'microstep_angle':f'{microstep_angle}'}
                data_to_send= f'{self.time_}\t{self.settings['SET_PID_P']}\t{self.settings['SET_PID_I']}\t{self.settings['SET_PRESSURE']}\t{measured_pressure}\t{motor_data['init_pos']}\t{angle_change}\t{motor_data['set_microsteps']}\t{motor_data['final_pos']}\t{motor_data['microstep_angle']}\t{p_term}\t{i_term}\t{d_term}\n'
                
                try:
                    s_ = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    s_.connect((self.ip, self.port+1))
                    s_.sendall(data_to_send.encode('utf-8'))
                    s_.close()  
                except:
                    pass
                
            index+=1
            if index>=int(self.settings['SET_PID_SUMMATION_POINTS']):
                self.error_sum=0
                index=0

    def run(self):
        srvr=threading.Thread(target=self.server)
        file_save_srvr=threading.Thread(target=self.file_save_server)
        temp_cntrl=threading.Thread(target=self.pressure_control)
        threads=[srvr,file_save_srvr,temp_cntrl]
        for thread in threads:
            thread.daemon=True
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()


# cntrl=control()
# cntrl.run()