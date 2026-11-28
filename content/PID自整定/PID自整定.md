---
title: PID自整定：继电器法与最小二乘辨识
date: 2026-10-27 20:56:35
tags:
  - 控制理论
  - PID
  - 技术笔记
---

本文整理 PID 自整定的基本架构：先通过安全的试验获得输入输出数据，再用继电器反馈或最小二乘法得到振荡特征或对象模型，最后按选定的整定规则计算 PID 参数并验证。


## 一、整体架构与适用范围

PID 自整定可拆为四层：

1. **试验管理**：检查运行条件，选择阶跃或继电器试验，限定输入幅值、输出范围、超时和异常退出条件。
2. **数据采集**：以固定采样周期记录控制输入 $u[k]$、测量输出 $y[k]$ 和时间戳；去除明显无效点并估计稳态值。
3. **辨识与整定**：继电器法直接估计临界增益和周期；最小二乘法先估计模型参数，再由模型计算 PID 参数。
4. **验证与保存**：限幅运行新参数，检查超调、稳定时间、稳态误差和执行器饱和；满足条件后再保存，失败则恢复旧参数。

自整定不是在任何工况下都安全。试验前应确认执行器有余量、过程变量有安全边界，并提供人工停止入口。非线性、时变、强噪声或明显死区对象往往需要分段模型或更保守的整定规则。

## 二、继电器反馈法

### 2.1 原理

继电器法用两位控制器替代 PID，在设定值附近施加幅值约为 $d$ 的正负切换：

$$
u(t)=u_0+d\,\mathrm{sgn}(r-y(t))
$$


其中 $u_0$ 是工作点偏置。对象通常产生近似持续振荡。记录稳定后的输出振荡周期 $T_u$，并估算输出振幅 $a$（宜用峰峰值的一半或对若干周期取平均）。理想对称继电器的描述函数给出临界增益近似：


$$
K_u\approx\frac{4d}{\pi a}
$$

$K_u$ 和 $T_u$ 分别是临界增益和临界周期。Ziegler–Nichols 等规则可进一步由二者给出 $K_p,K_i,K_d$；实际产品应选较保守、符合对象约束的规则，不能把某一经验表当作通用最优值。

### 2.2 实现步骤与注意事项

在闭环稳定的工作点附近启用继电器；加入滞环 $h$（在 $r-y>h$ 与 $r-y<-h$ 时切换），避免噪声导致高频抖动。等待振荡进入稳定段后，检测同方向过零或峰值以计算周期；跳过启动阶段，对多个周期求均值。振幅可由峰值和谷值计算：$a=(y_{max}-y_{min})/2$。若振幅持续增长、输出触及限制、周期漂移过大或试验超时，应立刻退出并恢复原控制。

继电器幅值需足以克服噪声和静摩擦，又不能使过程越过安全边界。偏置与不对称继电器会影响估计；明显非线性、纯滞后或多振荡模态时，所得临界参数只是特定工作点下的近似。

### 2.3 matlab仿真实现
#### 2.3.1 一阶惯性对象
$$
G(s) = \frac{K}{(\tau*s+1)}
$$
这里采用继电器法进行PID参数整定。使用增量式PID进行闭环控制。仿真中模型迭代周期和PID控制周期可以单独配置。
![[pid-tuning-result.png]]
<details>
<summary>点击展开/折叠matlab代码</summary>


```
%% 纯一阶惯性系统：自动辨识 + 增量型PID
% 仿真步长 h 与控制步长 Ts 分离
% 对象：G(s) = K/(tau*s+1)

clear; clc; close all;

%% 1. 对象参数
K_real   = 2.0;
tau_real = 1.0;

h  = 0.001;
Ts = 0.01;

assert(Ts >= h && abs(Ts/h-round(Ts/h)) < 1e-9, ...
    'Ts/h 必须为正整数');

Nc = round(Ts/h);

%% 2. 继电器测试阶段
d = 1.0;
T_test = 40;
N = round(T_test/h)+1;
t = (0:N-1)'*h;

y = zeros(N,1);
u = zeros(N,1);

u_hold = d;

for k = 1:N-1

    % 测试输入只在控制时刻更新
    if mod(k-1,Nc) == 0
        if t(k) < 20
            u_hold = d;
        else
            u_hold = -d;
        end
    end

    u(k) = u_hold;

    % 纯一阶惯性系统
    dy = (-y(k)+K_real*u(k))/tau_real;
    y(k+1) = y(k)+h*dy;
end
u(N) = u(N-1);

%% 3. 对象参数辨识
idx_ss = t >= 15 & t <= 19;
y_ss = mean(y(idx_ss));

K_est = y_ss/d;

target = 0.6321205588*y_ss;
idx_tau = find(t >= 0 & t < 20 & y >= target,1,'first');

assert(~isempty(idx_tau),'未找到时间常数估计点');

tau_est = t(idx_tau);

%% 4. PI/PID参数自动计算
% IMC型PI整定
lambda = max(tau_est/2, Ts);

Kp = tau_est/(K_est*lambda);
Ti = tau_est;
Td = 0;

Ki = Kp/Ti;
Kd = Kp*Td;

fprintf('\n===== 对象辨识 =====\n');
fprintf('K_real   = %.4f\n',K_real);
fprintf('K_est    = %.4f\n',K_est);
fprintf('tau_real = %.4f s\n',tau_real);
fprintf('tau_est  = %.4f s\n',tau_est);

fprintf('\n===== 增量型PID参数 =====\n');
fprintf('Kp = %.4f\n',Kp);
fprintf('Ki = %.4f\n',Ki);
fprintf('Kd = %.4f\n',Kd);
fprintf('lambda = %.4f s\n',lambda);

%% 5. 增量型PID闭环
T_pid = 30;
N2 = round(T_pid/h)+1;
t2 = (0:N2-1)'*h;

r = 1.0;

y2 = zeros(N2,1);
u2 = zeros(N2,1);

u_min = -2;
u_max =  2;

% 误差历史
e_k   = r-y2(1);
e_k1  = e_k;
e_k2  = e_k;

u_hold = 0;

for k = 1:N2-1

    % 仅在控制时刻计算增量型PID
    if mod(k-1,Nc) == 0

        e_k = r-y2(k);

        % 增量型PID
        du = Kp*(e_k-e_k1) ...
           + Ki*Ts*e_k ...
           + Kd/Ts*(e_k-2*e_k1+e_k2);

        u_raw = u_hold + du;

        % 输出限幅
        u_new = min(max(u_raw,u_min),u_max);

        % 简单抗饱和：
        % 若增量会进一步推动饱和，则拒绝该增量
        if (u_raw > u_max && du > 0) || ...
           (u_raw < u_min && du < 0)
            u_new = u_hold;
        end

        u_hold = u_new;

        % 更新误差历史
        e_k2 = e_k1;
        e_k1 = e_k;
    end

    u2(k) = u_hold;

    % 对象以仿真步长积分
    dy = (-y2(k)+K_real*u2(k))/tau_real;
    y2(k+1) = y2(k)+h*dy;
end

u2(N2) = u2(N2-1);

%% 6. 性能指标
overshoot = max(0,(max(y2)-r)/abs(r))*100;
idx_settle = find(abs(y2-r)>0.02*abs(r),1,'last');

if isempty(idx_settle)
    settling_time = 0;
elseif idx_settle < N2
    settling_time = t2(idx_settle+1);
else
    settling_time = NaN;
end

IAE = sum(abs(r-y2))*h;

fprintf('\n===== 闭环性能 =====\n');
fprintf('超调量 = %.3f %%\n',overshoot);
fprintf('调节时间约 = %.3f s\n',settling_time);
fprintf('IAE = %.4f\n',IAE);

%% 7. 绘图
figure('Color','w');

subplot(3,1,1);
plot(t,y,'b','LineWidth',1.1);
grid on;
ylabel('y');
title('辨识测试阶段');

subplot(3,1,2);
plot(t2,y2,'b','LineWidth',1.2);
hold on;
yline(r,'r--','设定值');
grid on;
ylabel('y');
title('增量型PID闭环响应');

subplot(3,1,3);
stairs(t2,u2,'k','LineWidth',1.1);
grid on;
xlabel('时间 (s)');
ylabel('u');
title('增量型PID控制输出');
```
</details>


## 三、最小二乘法辨识

### 3.1 离散模型与回归形式

固定采样周期 $T_s$ 下，可用离散输入输出模型描述对象。以二阶 ARX 为例：

$$
y[k]+a_1y[k-1]+a_2y[k-2]=b_1u[k-1]+b_2u[k-2]+e[k]
$$

写成线性回归 $Y=\Phi\theta+E$，其中

$$
\theta=[a_1,a_2,b_1,b_2]^T,\quad
\varphi[k]=[-y[k-1],-y[k-2],u[k-1],u[k-2]]^T
$$

普通最小二乘估计为

$$
\hat\theta=(\Phi^T\Phi)^{-1}\Phi^TY
$$

实现时不应显式求逆；用 QR 或带主元的 Cholesky 求解更稳健。若数据持续到来，可用递推最小二乘（RLS）：

$$
K_k=\frac{P_{k-1}\varphi_k}{\lambda+\varphi_k^TP_{k-1}\varphi_k},\quad
\hat\theta_k=\hat\theta_{k-1}+K_k(y_k-\varphi_k^T\hat\theta_{k-1})
$$

$$
P_k=\lambda^{-1}(P_{k-1}-K_k\varphi_k^TP_{k-1})
$$

遗忘因子 $\lambda$ 接近 1 时适合缓慢变化对象；过小会让噪声影响变大。参数协方差、残差及条件数应一并监控。

### 3.2 matlab仿真实现
#### 3.2.1 一阶惯性对象
$$
G(s) = \frac{K}{(\tau*s+1)}
$$
这里采用最小二乘法进行PID参数整定。使用增量式PID进行闭环控制。

![[image-1.png]]

<details>
<summary>点击展开/折叠matlab代码</summary>

```
clc; clear; close all;
%% 1. 真实对象：G(s) = K/(tau*s+1)
K_real = 2.0;
tau_real = 1.0;

%% 2. 采样参数
Ts = 0.01;             % 辨识采样周期
Tmax = 40;              % 最大辨识时间
Nmax = round(Tmax/Ts) + 1;

u_min = 0;
u_max = 2;
u_id = (u_min + u_max)/2;   % 半量程输入 = 1

%% 3. 自动结束条件
min_time = 0.5;
rate_threshold = 0.01;     % 输出单位/s
stable_required = 30;

stable_count = 0;
t_switch = NaN;

%% 4. RLS 初始化
% y(k) = a*y(k-1) + b*u(k-1)
theta = [0.9; 0.1];        % 参数初值 [a;b]
P = eye(2)*1000;
lambda = 1.0;              % 无遗忘因子，适合本次固定对象辨识

%% 5. 辨识阶段
t_id = (0:Nmax-1)*Ts;
y_id = zeros(1,Nmax);
u_id_log = zeros(1,Nmax);
rate_log = nan(1,Nmax);

a_real = exp(-Ts/tau_real);
b_real = K_real*(1-a_real);

u_id_log(1) = u_id;

for k = 2:Nmax

    % 仿真对象：精确离散化的一阶系统
    y_id(k) = a_real*y_id(k-1) + ...
              b_real*u_id_log(k-1);

    % ---------- RLS 在线辨识 ----------
    phi = [y_id(k-1); u_id_log(k-1)];

    gain = P*phi/(lambda + phi'*P*phi);

    prediction_error = y_id(k) - phi'*theta;

    theta = theta + gain*prediction_error;

    P = (P - gain*phi'*P)/lambda;
    P = (P + P')/2;   % 数值对称化

    % ---------- 变化率判断 ----------
    rate = abs(y_id(k)-y_id(k-1))/Ts;
    rate_log(k) = rate;

    if t_id(k) >= min_time
        if rate < rate_threshold
            stable_count = stable_count + 1;
        else
            stable_count = 0;
        end
    end

    % 自动结束激励
    if stable_count >= stable_required
        t_switch = t_id(k);
        u_id_log(k) = u_min;
        break;
    else
        u_id_log(k) = u_id;
    end
end

if isnan(t_switch)
    error('辨识超时：未达到稳态判据。');
end

% 截取有效辨识数据
last = k;
t_id = t_id(1:last);
y_id = y_id(1:last);
u_id_log = u_id_log(1:last);
rate_log = rate_log(1:last);

%% 6. 离散参数转换为连续模型
a_est = theta(1);
b_est = theta(2);

if ~(a_est > 0 && a_est < 1)
    error('辨识得到的 a 不在 (0,1) 内，无法可靠转换时间常数。');
end

K_est = b_est/(1-a_est);
tau_est = -Ts/log(a_est);

fprintf('\n========== RLS 辨识结果 ==========\n');
fprintf('真实 K = %.5f, 辨识 K = %.5f\n',K_real,K_est);
fprintf('真实 tau = %.5f s, 辨识 tau = %.5f s\n',...
        tau_real,tau_est);
fprintf('辨识结束时间 = %.3f s\n',t_switch);
fprintf('辨识参数 a = %.7f, b = %.7f\n',a_est,b_est);

%% 7. 由模型计算 PI 参数
% IMC-PI：lambda_c = tau/2
lambda_c = max(tau_est/2,Ts);

Kp = tau_est/(K_est*lambda_c);
Ti = tau_est;
Ki = Kp/Ti;
Kd = 0;

fprintf('\n========== PI 参数 ==========\n');
fprintf('Kp = %.6f\n',Kp);
fprintf('Ki = %.6f\n',Ki);
fprintf('Kd = %.6f\n',Kd);
fprintf('Ti = %.6f s\n',Ti);

%% 8. 增量式 PI 闭环仿真
T_closed = 30;
Ncl = round(T_closed/Ts)+1;
t_cl = (0:Ncl-1)*Ts;

r = 1.0;
y_cl = zeros(1,Ncl);
u_cl = zeros(1,Ncl);
e_cl = zeros(1,Ncl);

e1 = 0;
u_hold = 0;

for k = 2:Ncl

    e = r-y_cl(k-1);

    % 增量式 PI
    du = Kp*(e-e1) + Ki*Ts*e;

    u_try = u_hold+du;
    u_new = min(max(u_try,u_min),u_max);

    % 简单增量式抗饱和
    if (u_try > u_max && du > 0) || ...
       (u_try < u_min && du < 0)
        u_new = u_hold;
    end

    u_hold = u_new;
    e1 = e;

    u_cl(k) = u_hold;
    e_cl(k) = e;

    % 使用真实对象进行闭环验证
    y_cl(k) = a_real*y_cl(k-1) + ...
              b_real*u_cl(k-1);
end

%% 9. 绘图
figure('Name','RLS自动辨识');

subplot(3,1,1);
plot(t_id,y_id,'LineWidth',1.4);
grid on;
ylabel('y');
title('半量程激励响应');
xline(t_switch,'--r','结束时刻');

subplot(3,1,2);
stairs(t_id,u_id_log,'LineWidth',1.4);
grid on;
ylabel('u');
title('辨识输入');
xline(t_switch,'--r');

subplot(3,1,3);
plot(t_id,rate_log,'LineWidth',1.2);
hold on;
yline(rate_threshold,'--r','阈值');
grid on;
xlabel('时间 (s)');
ylabel('|dy/dt|');
title('输出变化率');
xline(t_switch,'--k');

figure('Name','辨识模型计算PI并闭环验证');

subplot(2,1,1);
plot(t_cl,y_cl,'LineWidth',1.5);
hold on;
yline(r,'--r','目标值');
grid on;
ylabel('输出 y');
title('闭环输出');

subplot(2,1,2);
stairs(t_cl,u_cl,'LineWidth',1.4);
grid on;
xlabel('时间 (s)');
ylabel('输入 u');
title('增量式 PI 控制输入');
ylim([u_min-0.1,u_max+0.1]);

```
</details>

## 四、制冷机对象


