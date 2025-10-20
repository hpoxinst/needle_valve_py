'''
Author: Soumyadip Halder
'''
import sys, time, numpy as np
sys.path.append('D:/lakeshore_346_data')
from Trinamic import Trinamic_PD42
from flow import measure_teslatron
from rpt200 import rpt200
from MKS910 import measure_pressure_MKS
from itc_read import read_itc
motor_mks_com_port='COM6'
motor_mks_baud=115200
motor = Trinamic_PD42.motor_driver(motor_mks_com_port,motor_mks_baud)

def file_operation(file,string):
    file=f'{sys.path[0]}\\{file}'
    with open(file, mode='a') as f:
        f.write(string)

# if motor.power_off_history(reset=True)==0:
#     motor.set_zero()
#'set_microsteps':f'{set_microsteps}','motor_limit':f'{stop}','microstep_angle':f'{microstep_angle}'}
    
save_file='test.txt'
file_operation(file=save_file, string='mot_init_pos(usteps)\tmot_final_pos(usteps)\tmot_set_usteps\tmot_limit(binary)\tustep_angle\tPT2_temp(K)\tVTI_temp(K)\tflow(umol/s)\tVTI_pressure_omega_IMS(mbar)\tVTI_pressure_omega_old_teslatron(mbar)\tVTI_pressure_rpt(mbar)\tVTI_pressure_mks_pirani(mbar)\tVTI_pressure_mks_piezo(mbar)\tVTI_pressure_mks_combined_3_dig(mbar)\tVTI_pressure_mks_combined_4_dig(mbar)\n')
angle_values= np.linspace(start=0,stop=-360,num=37)
angle_values=np.append(angle_values,angle_values[::-1])
print(angle_values)
#for angle in angle_values:####
pressure_gauge = rpt200(1)
while True:
    string=''
    vals= motor.move_instruction(get_set='get')######
    time.sleep(20)
    vals=list(vals.values())
    vals='\t'.join(vals)
    string+=vals
    vals=measure_teslatron()
    vals=np.multiply(vals,[1,1,1,0.01])
    vals='\t'.join(vals.astype(str).tolist())
    vals=f'\t{vals}'
    string+=vals+f'\t{read_itc()}\t{pressure_gauge.get_pressure()}'
    for i in range(1,5):
        command=f'@253PR{i}?'
        string+=f'\t{measure_pressure_MKS(motor_mks_com_port,motor_mks_baud,command=command)}'
    string+='\n'
    print(string)
    file_operation(file=save_file,string=string)



#'init_pos':initial_position*microstep_angle,'final_pos':final_position*microstep_angle,'change_pos':change_in_position*microstep_angle, 'motor_limit':stop