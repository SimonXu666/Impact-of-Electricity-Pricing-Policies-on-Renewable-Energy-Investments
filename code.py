# 复现Impact of Electricity Pricing Policies on Renewable Energy Investments and Carbon Emissions
# 2026年1月23日
# 峰谷电价vs平价电价

import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import minimize

an = 30000
ad = 40000
gamma = 13
delta = 3

def f_Dd(pd,pn): return ad - gamma * pd + delta * pn
def f_Dn(pd,pn): return an - gamma * pn + delta * pd


def f_g(x): # 数值计算精度问题
    x = x/100
    return  x**3 /3 + 50 * x**2

con_source = {
    'type':'nuclear',
    'qn':1,
    'qd':1,
    'beta':161.2,
    'v':141.6}

ren_source = {
    'type':'wind',
    'qn':0.25,
    'qd':0.28,
    'beta':249.2*0.25,
    'v':0}


def f_flat_profit(Vars):
    pn = Vars[0]
    pd = Vars[0]
    kc = Vars[1]
    kr = Vars[2]

    Dn = f_Dn(pd,pn)
    Dd = f_Dd(pd,pn)

    revenue = pn * Dn + pd * Dd

    Power_newC_n_1 = min(kc, max(0, Dn - kr))
    Power_newC_n_0 = min(kc, Dn)
    
    Power_C_n_1 = max(0, Dn - kc - kr)
    Power_C_n_0 = max(0, Dn - kc)
    
    Power_newC_d_1 = min(kc, max(0, Dd - kr))
    Power_newC_d_0 = min(kc, Dd)
    
    Power_C_d_1 = max(0, Dd - kc - kr)
    Power_C_d_0 = max(0, Dd - kc)
    
    operation_cost =  ren_source['qn'] * (con_source['v'] * Power_newC_n_1 + f_g(Power_C_n_1)) + \
                      (1 - ren_source['qn']) * (con_source['v'] * Power_newC_n_0 + f_g(Power_C_n_0)) +\
                      ren_source['qd'] * (con_source['v'] * Power_newC_d_1 + f_g(Power_C_d_1)) + \
                      (1 - ren_source['qd']) * (con_source['v'] * Power_newC_d_0 + f_g(Power_C_d_0))
                      
    invest_cost = con_source['beta'] * kc + ren_source['beta'] * kr
    
    profit = revenue - operation_cost - invest_cost

    return profit/1e6


qn_array = np.arange(0,0.46,0.05)
result_flat = []

for qn in qn_array:
    ren_source['qn'] = qn
    res = minimize(lambda x: -f_flat_profit(x),x0=[1600,5000,6000],
                   bounds=[(0,3e3),(0,1e4),(0,1e5),],
                   method='Nelder-Mead',
                   options={'maxiter': 1000,    # 增加最大迭代次数
                            'maxfev': 5000,     # 增加最大函数评估次数
                            'xatol': 1e-1,      # 设置x的容忍度
                            'fatol': 1})        # 设置函数的容忍度)#
    if res.success: result_flat.append(res.x)
result_flat = np.array(result_flat)

def f_peak_profit(Vars):
    pn = Vars[0]
    pd = Vars[1]
    kc = Vars[2]
    kr = Vars[3]

    Dn = f_Dn(pd,pn)
    Dd = f_Dd(pd,pn)

    revenue = pn * Dn + pd * Dd

    Power_newC_n_1 = min(kc, max(0, Dn - kr))
    Power_newC_n_0 = min(kc, Dn)
    
    Power_C_n_1 = max(0, Dn - kc - kr)
    Power_C_n_0 = max(0, Dn - kc)
    
    Power_newC_d_1 = min(kc, max(0, Dd - kr))
    Power_newC_d_0 = min(kc, Dd)
    
    Power_C_d_1 = max(0, Dd - kc - kr)
    Power_C_d_0 = max(0, Dd - kc)
    
    operation_cost =  ren_source['qn'] * (con_source['v'] * Power_newC_n_1 + f_g(Power_C_n_1)) + \
                      (1 - ren_source['qn']) * (con_source['v'] * Power_newC_n_0 + f_g(Power_C_n_0)) +\
                      ren_source['qd'] * (con_source['v'] * Power_newC_d_1 + f_g(Power_C_d_1)) + \
                      (1 - ren_source['qd']) * (con_source['v'] * Power_newC_d_0 + f_g(Power_C_d_0))
                      
    invest_cost = con_source['beta'] * kc + ren_source['beta'] * kr
    
    profit = revenue - operation_cost - invest_cost

    return profit/1e6

result_peak = []

for qn in qn_array:
    ren_source['qn'] = qn
    res = minimize(lambda x: -f_peak_profit(x),x0=[1600,2000,3000,3000],
                   bounds=[(0,3e3),(0,3e3),(0,1e4),(0,1e5),],
                   method='Nelder-Mead',
                   options={'maxiter': 1000,
                            'maxfev': 5000,
                            'xatol': 1e-1,
                            'fatol': 1})
    if res.success: result_peak.append(res.x)
result_peak = np.array(result_peak)



def f_ECE(Vars, pricetype='flat'):
    e = 0
    if pricetype=='flat':
        pn = Vars[0]
        pd = Vars[0]
        kc = Vars[1]
        kr = Vars[2]
    elif pricetype=='peak':
        pn = Vars[0]
        pd = Vars[1]
        kc = Vars[2]
        kr = Vars[3]
        
    Dn = f_Dn(pd,pn)
    Dd = f_Dd(pd,pn)

    Power_newC_n_1 = min(kc, max(0, Dn - kr))
    Power_newC_n_0 = min(kc, Dn)
    
    Power_C_n_1 = max(0, Dn - kc - kr)
    Power_C_n_0 = max(0, Dn - kc)
    
    Power_newC_d_1 = min(kc, max(0, Dd - kr))
    Power_newC_d_0 = min(kc, Dd)
    
    Power_C_d_1 = max(0, Dd - kc - kr)
    Power_C_d_0 = max(0, Dd - kc)
    
    ECE =  ren_source['qn'] * (e * Power_newC_n_1 + Power_C_n_1) + \
            (1 - ren_source['qn']) * (e * Power_newC_n_0 + Power_C_n_0) +\
            ren_source['qd'] * (e * Power_newC_d_1 + Power_C_d_1) + \
            (1 - ren_source['qd']) * (e * Power_newC_d_0 + Power_C_d_0)

    return ECE

ECEs_flat = []
ECEs_peak = []
for i in range(len(qn_array)):
    ren_source['qn'] = qn_array[i]
    ECEs_flat.append(f_ECE(result_flat[i],'flat'))
    ECEs_peak.append(f_ECE(result_peak[i],'peak'))


plt.subplot(311)
plt.title('renewable energy')
plt.plot(qn_array, result_flat[:,2], color='r',marker='*',markersize=10,label='flat')
plt.plot(qn_array, result_peak[:,3], color='b',marker='o',markersize=10,label='peak')
plt.legend()

plt.subplot(312)
plt.title('conventional energy')
plt.plot(qn_array, result_flat[:,1], color='r',marker='*',markersize=10,label='flat')
plt.plot(qn_array, result_peak[:,2], color='b',marker='o',markersize=10,label='peak')
plt.legend()

plt.subplot(313)
plt.title('carbon emission')
plt.plot(qn_array, ECEs_flat, color='r',marker='*',markersize=10,label='flat')
plt.plot(qn_array, ECEs_peak, color='b',marker='o',markersize=10,label='peak')
plt.ylim([18000,22000])
plt.legend()

