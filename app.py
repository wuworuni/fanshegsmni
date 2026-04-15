import streamlit as st
import numpy as np
import plotly.graph_objects as go
import pandas as pd
import math

# 页面配置
st.set_page_config(
    page_title="反射光栅模拟器 | 物理教学版",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定义CSS
st.markdown("""
<style>
    .stApp { background-color: #0f1a2f; }
    .main-header {
        font-size: 2.8rem;
        font-weight: 800;
        background: linear-gradient(90deg, #60a5fa, #38bdf8);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 0.5rem;
        padding-bottom: 0.5rem;
        border-bottom: 3px solid #3498db;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #94a3b8;
        text-align: center;
        margin-bottom: 2rem;
    }
    .section-title {
        font-size: 1.5rem;
        color: #60a5fa;
        margin-top: 1.5rem;
        margin-bottom: 1rem;
        padding-left: 1rem;
        border-left: 4px solid #3498db;
        font-weight: 600;
    }
    .param-card {
        background: #1e293b;
        border-radius: 10px;
        padding: 1.2rem;
        margin: 0.8rem 0;
        border: 1px solid #334155;
        color: #e2e8f0;
    }
    .data-card {
        background: #1e293b;
        border-radius: 10px;
        padding: 1rem;
        margin: 0.5rem 0;
        border: 1px solid #334155;
        color: #e2e8f0;
    }
    .formula-box {
        background: #1e293b;
        border-left: 4px solid #3498db;
        padding: 1rem;
        margin: 1rem 0;
        border-radius: 0 8px 8px 0;
        font-family: "Times New Roman", serif;
        color: #e2e8f0;
    }
    .knowledge-card {
        background: #1e293b;
        border-radius: 10px;
        padding: 1.2rem;
        margin: 1rem 0;
        border: 1px solid #475569;
        color: #e2e8f0;
    }
</style>
""", unsafe_allow_html=True)

# 应用标题
st.markdown('<h1 class="main-header">🔬 反射光栅模拟器</h1>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">面向物理教学的交互式工具 | 探索衍射、干涉与光栅效应</p>', unsafe_allow_html=True)

# 侧边栏 - 参数控制
with st.sidebar:
    st.markdown("## ⚙️ 控制面板")
    
    st.markdown("### 光源参数")
    wavelength = st.slider("波长 λ (nm)", 400, 700, 532, 
                          help="入射光波长，400-700nm可见光")
    
    st.markdown("### 入射条件")
    theta_inc = st.slider("入射角 θᵢ (°)", 0, 80, 30,
                         help="入射光与光栅法线的夹角")
    
    # 光束数量控制
    beam_count = st.slider("光束数量", 1, 6, 3,
                          help="显示的光束数量（从不同刻槽反射）")
    
    st.markdown("### 光栅参数")
    grating_const = st.slider("光栅常数 d (μm)", 0.5, 10.0, 2.0, 0.1,
                             help="相邻刻线间距")
    groove_angle = st.slider("刻槽斜面角度 γ (°)", 5, 60, 20,
                           help="刻槽斜面与光栅平面的夹角")
    
    st.markdown("### 衍射参数")
    max_diff_order = st.slider("计算衍射级数", 1, 7, 3,
                              help="计算的衍射级数（±m）")
    
    st.markdown("### 观察条件")
    screen_dist = st.slider("观察屏距离 L (m)", 0.1, 2.0, 1.0, 0.1,
                           help="观察屏到光栅的距离")
    
    # 注意：这里已经删除了重置按钮

# 波长-颜色转换函数
def wavelength_to_color(wavelength_nm):
    """将波长(400-700nm)转换为RGB颜色"""
    w = float(wavelength_nm)
    
    if w < 440:
        R = -(w - 440) / (440 - 380)
        G = 0.0
        B = 1.0
    elif w < 490:
        R = 0.0
        G = (w - 440) / (490 - 440)
        B = 1.0
    elif w < 510:
        R = 0.0
        G = 1.0
        B = -(w - 510) / (510 - 490)
    elif w < 580:
        R = (w - 510) / (580 - 510)
        G = 1.0
        B = 0.0
    elif w < 645:
        R = 1.0
        G = -(w - 645) / (645 - 580)
        B = 0.0
    else:
        R = 1.0
        G = 0.0
        B = 0.0
    
    # 伽马校正
    gamma = 0.8
    if w < 420:
        factor = 0.3 + 0.7 * (w - 380) / (420 - 380)
    elif w < 701:
        factor = 1.0
    else:
        factor = 0.3 + 0.7 * (780 - w) / (780 - 700)
    
    R = int(255 * ((R * factor) ** gamma))
    G = int(255 * ((G * factor) ** gamma))
    B = int(255 * ((B * factor) ** gamma))
    
    return f'rgb({R},{G},{B})'

# 物理计算函数
def calculate_diffraction_angles(d, theta_i, lam, m_max):
    """计算各衍射级的角度"""
    theta_i_rad = math.radians(theta_i)
    wavelength_m = lam * 1e-9
    d_m = d * 1e-6
    
    angles = {}
    
    for m in range(-m_max, m_max + 1):
        sin_theta_m = m * wavelength_m / d_m - math.sin(theta_i_rad)
        if -1 <= sin_theta_m <= 1:
            theta_m_rad = math.asin(sin_theta_m)
            angle_deg = math.degrees(theta_m_rad)
            if 0 <= angle_deg <= 90:
                angles[m] = angle_deg
            else:
                angles[m] = None
        else:
            angles[m] = None
    
    return angles

def calculate_intensity_profile(d, theta_i, lam, L, points=1000):
    """计算光强分布（多光束干涉）"""
    x = np.linspace(-L*0.8, L*0.8, points)
    intensity = np.zeros_like(x)
    
    angles = calculate_diffraction_angles(d, theta_i, lam, 3)
    
    for m, theta_m in angles.items():
        if theta_m is not None:
            # 衍射光束的干涉贡献
            phase = 2 * np.pi * (math.sin(math.radians(theta_m)) - math.sin(math.radians(theta_i))) * x * 1e3 / (lam * 1e-9)
            intensity += np.cos(phase)
    
    intensity = np.abs(intensity)
    if np.max(intensity) > 0:
        intensity = intensity / np.max(intensity)
    
    return x, intensity, angles

def create_3d_grating(d, groove_angle, n_grooves=6):
    """创建3D光栅模型，返回尖端顶点位置"""
    groove_width = d * 0.8
    groove_height = groove_width * math.tan(math.radians(groove_angle)) * 0.6
    
    vertices_list = []
    faces_list = []
    apex_points = []
    
    for i in range(min(n_grooves, 6)):
        x_start = i * d
        
        # 钝角三角形顶点
        apex_x = x_start + groove_width * 0.6
        apex_z = groove_height
        
        apex_points.append([apex_x, 0.005, apex_z])
        
        v = [
            [x_start, 0, 0],
            [x_start + groove_width, 0, 0],
            [x_start, 0.01, 0],
            [x_start + groove_width, 0.01, 0],
            [apex_x, 0, apex_z],
            [apex_x, 0.01, apex_z]
        ]
        
        vertices_list.append(v)
        
        faces_list.extend([
            [v[0], v[1], v[4]],
            [v[2], v[3], v[5]],
            [v[0], v[2], v[5], v[4]],
            [v[4], v[5], v[3], v[1]],
        ])
    
    return vertices_list, faces_list, groove_height, apex_points

# 主界面布局
tab1, tab2, tab3 = st.tabs(["📊 三维可视化", "📈 数据分析", "📚 物理原理"])

with tab1:
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown('<h3 class="section-title">三维光路与衍射</h3>', unsafe_allow_html=True)
        
        # 计算衍射角度
        angles = calculate_diffraction_angles(
            grating_const, theta_inc, wavelength, max_diff_order
        )
        
        # 创建3D图形
        fig_3d = go.Figure()
        
        # 添加光栅
        vertices, faces, groove_height, apex_points = create_3d_grating(
            grating_const, groove_angle, n_grooves=6
        )

        for face in faces:
            x_vals = [point[0] for point in face]
            y_vals = [point[1] for point in face]
            z_vals = [point[2] for point in face]
            
            fig_3d.add_trace(go.Mesh3d(
                x=x_vals, y=y_vals, z=z_vals,
                color='#4a5a7a',
                opacity=0.8,
                flatshading=True,
                showscale=False,
                lighting=dict(diffuse=0.8, ambient=0.6),
                name="光栅刻槽"
            ))

        # 波长对应颜色
        beam_color = wavelength_to_color(wavelength)
        beam_length = 0.9
        
        # 添加入射光束和所有衍射级
        for i in range(min(beam_count, len(apex_points))):
            apex = apex_points[i]
            x_apex, y_apex, z_apex = apex
            
            # 入射光束起点
            incident_start_x = x_apex + beam_length * math.cos(math.radians(theta_inc))
            incident_start_z = z_apex + beam_length * math.sin(math.radians(theta_inc))
            
            # 绘制入射光束
            fig_3d.add_trace(go.Scatter3d(
                x=[incident_start_x, x_apex],
                y=[y_apex, y_apex],
                z=[incident_start_z, z_apex],
                mode='lines',
                line=dict(color=beam_color, width=7),
                name='入射光束' if i==0 else '',
                showlegend=i==0
            ))
            
            # 绘制所有衍射级
            diffraction_shown = set()
            for m, theta_m in angles.items():
                if theta_m is not None and m not in diffraction_shown:
                    theta_m_rad = math.radians(theta_m)
                    diff_length = beam_length * 0.8
                    
                    # 计算衍射方向
                    if m == 0:  # 零级反射
                        diff_end_x = x_apex - diff_length * math.cos(math.radians(theta_inc))
                        diff_end_z = z_apex + diff_length * math.sin(math.radians(theta_inc))
                    else:  # 衍射级
                        diff_end_x = x_apex - diff_length * math.cos(theta_m_rad)
                        diff_end_z = z_apex + diff_length * math.sin(theta_m_rad)
                    
                    # 调整透明度和线型
                    opacity = 0.9 / (abs(m) + 1)
                    if m == 0:
                        line_style = 'solid'
                    elif m % 2 == 0:
                        line_style = 'dash'
                    else:
                        line_style = 'dot'
                    
                    # 绘制衍射光束
                    fig_3d.add_trace(go.Scatter3d(
                        x=[x_apex, diff_end_x],
                        y=[y_apex, y_apex],
                        z=[z_apex, diff_end_z],
                        mode='lines',
                        line=dict(
                            color=beam_color,
                            width=6,
                            dash=line_style
                        ),
                        opacity=opacity,
                        name=f'衍射级 m={m}' if i==0 else '',
                        showlegend=(i==0 and m in [-3, -2, -1, 0, 1, 2, 3])
                    ))
                    
                    diffraction_shown.add(m)

        # 更新布局
        fig_3d.update_layout(
            scene=dict(
                xaxis=dict(title='X轴 (mm)', range=[-0.5, grating_const*6+0.5]),
                yaxis=dict(title='Y轴 (mm)', range=[-0.01, 0.02]),
                zaxis=dict(title='Z轴 (mm)', range=[-0.2, groove_height*3]),
                aspectmode='manual',
                aspectratio=dict(x=2, y=0.3, z=1),
                camera=dict(
                    eye=dict(x=1.5, y=1.5, z=1)
                ),
                bgcolor='#0f1a2f'
            ),
            margin=dict(l=0, r=0, b=0, t=30),
            height=600,
            showlegend=True,
            legend=dict(
                yanchor="top",
                y=0.99,
                xanchor="left",
                x=0.01,
                bgcolor='rgba(30, 41, 59, 0.9)',
                font=dict(color='white'),
                itemsizing='constant'
            ),
            plot_bgcolor='#0f1a2f',
            paper_bgcolor='#0f1a2f'
        )
        
        st.plotly_chart(fig_3d, use_container_width=True)
    
    with col2:
        st.markdown('<h3 class="section-title">衍射数据</h3>', unsafe_allow_html=True)
        
        # 创建衍射角表格
        diffraction_data = []
        for m, angle in angles.items():
            if angle is not None:
                diffraction_data.append({
                    "衍射级 m": m,
                    "衍射角 θₘ (°)": f"{angle:.2f}",
                    "屏上位置 (cm)": f"{screen_dist * math.tan(math.radians(angle)) * 100:.2f}"
                })

        if diffraction_data:
            df_diff = pd.DataFrame(diffraction_data)
            st.dataframe(df_diff, use_container_width=True, hide_index=True)
        else:
            st.info("当前参数下无可见衍射级")
        
        # 物理参数卡片
        st.markdown('<h3 class="section-title">物理参数</h3>', unsafe_allow_html=True)
        st.markdown(f"""
        <div class="param-card">
            <p><strong>光栅方程：</strong>d(sinθᵢ + sinθₘ) = mλ</p>
            <p><strong>当前计算：</strong></p>
            <p>{grating_const}μm × (sin{theta_inc}° + sinθₘ) = m × {wavelength}nm</p>
            <p><strong>当前光束颜色：</strong> <span style="color:{beam_color};font-weight:bold;">■ 波长 {wavelength}nm</span></p>
        </div>
        """, unsafe_allow_html=True)

with tab2:
    st.markdown('<h3 class="section-title">光强分布分析</h3>', unsafe_allow_html=True)
    
    # 计算光强分布
    x, intensity, angles_int = calculate_intensity_profile(
        grating_const, theta_inc, wavelength, screen_dist
    )
    
    # 创建光强分布图
    fig_intensity = go.Figure()
    
    fig_intensity.add_trace(go.Scatter(
        x=x*100,
        y=intensity,
        mode='lines',
        name='光强分布',
        line=dict(color=wavelength_to_color(wavelength), width=3),
        fill='tozeroy',
        fillcolor=f'rgba({wavelength_to_color(wavelength)[4:-1]}, 0.2)'
    ))
    
    # 标记衍射极大位置
    for m, angle in angles_int.items():
        if angle is not None and m != 0:
            x_pos = screen_dist * math.tan(math.radians(angle)) * 100
            if min(x*100) <= x_pos <= max(x*100):
                fig_intensity.add_vline(
                    x=x_pos,
                    line_dash="dash",
                    line_color="#f59e0b",
                    opacity=0.6,
                    annotation_text=f"m={m}",
                    annotation_position="top right"
                )
    
    # 配置图表
    fig_intensity.update_layout(
        title=dict(
            text=f"衍射光强分布 | λ={wavelength}nm, d={grating_const}μm, θᵢ={theta_inc}°",
            font=dict(size=16, color='white')
        ),
        xaxis=dict(
            title="观察屏位置 (cm)",
            gridcolor='rgba(100,100,100,0.3)',
            zerolinecolor='rgba(100,100,100,0.5)',
            color='white'
        ),
        yaxis=dict(
            title="相对强度 I/I₀",
            range=[0, 1.1],
            gridcolor='rgba(100,100,100,0.3)',
            zerolinecolor='rgba(100,100,100,0.5)',
            color='white'
        ),
        plot_bgcolor='#1e293b',
        paper_bgcolor='#0f1a2f',
        height=400,
        showlegend=False
    )
    
    # 显示图表（标准英文工具栏）
    st.plotly_chart(fig_intensity, use_container_width=True)
    
    # 角色散分析
    st.markdown('<h3 class="section-title">角色散分析</h3>', unsafe_allow_html=True)
    
    wavelengths_range = np.linspace(400, 700, 100)
    angular_dispersions = []
    
    for wl in wavelengths_range:
        d_m = grating_const * 1e-6
        m = 1
        theta_i_rad = math.radians(theta_inc)
        
        sin_theta_m = m * wl*1e-9 / d_m - math.sin(theta_i_rad)
        if abs(sin_theta_m) <= 1:
            theta_m = math.asin(sin_theta_m)
            dispersion = m / (d_m * math.cos(theta_m))
            angular_dispersions.append(math.degrees(dispersion) * 1e-9)
        else:
            angular_dispersions.append(0)
    
    fig_dispersion = go.Figure()
    
    fig_dispersion.add_trace(go.Scatter(
        x=wavelengths_range,
        y=angular_dispersions,
        mode='lines',
        name='角色散',
        line=dict(color='#2ecc71', width=3)
    ))
    
    # 标记当前波长
    d_m = grating_const * 1e-6
    m = 1
    sin_theta_m = m * wavelength*1e-9 / d_m - math.sin(math.radians(theta_inc))
    if abs(sin_theta_m) <= 1:
        theta_m = math.asin(sin_theta_m)
        dispersion = m / (d_m * math.cos(theta_m))
        current_disp = math.degrees(dispersion) * 1e-9
        
        fig_dispersion.add_vline(
            x=wavelength,
            line_dash="dash",
            line_color="#f59e0b",
            opacity=0.6,
            annotation_text=f"当前: {current_disp:.3f}°/nm",
            annotation_position="top right"
        )
    
    # 配置图表
    fig_dispersion.update_layout(
        title=dict(
            text="角色散 dθ/dλ 随波长变化",
            font=dict(size=16, color='white')
        ),
        xaxis=dict(
            title="波长 λ (nm)",
            gridcolor='rgba(100,100,100,0.3)',
            range=[400, 700],
            color='white'
        ),
        yaxis=dict(
            title="角色散 (度/nm)",
            gridcolor='rgba(100,100,100,0.3)',
            color='white'
        ),
        plot_bgcolor='#1e293b',
        paper_bgcolor='#0f1a2f',
        height=350
    )
    
    # 显示图表（标准英文工具栏）
    st.plotly_chart(fig_dispersion, use_container_width=True)

with tab3:
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown('<h3 class="section-title">光栅方程与衍射原理</h3>', unsafe_allow_html=True)
        
        st.markdown("""
        <div class="formula-box">
        <h4>🔍 反射光栅方程</h4>
        <p style="text-align: center; font-size: 1.5em; font-weight: bold;">
        d(sinθᵢ + sinθₘ) = mλ
        </p>
        <p>其中：</p>
        <ul>
            <li><strong>d</strong> - 光栅常数（刻线间距）</li>
            <li><strong>θᵢ</strong> - 入射角（相对于法线）</li>
            <li><strong>θₘ</strong> - 第m级衍射角</li>
            <li><strong>m</strong> - 衍射级数（整数，0, ±1, ±2, ...）</li>
            <li><strong>λ</strong> - 光波长</li>
        </ul>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div class="knowledge-card">
        <h4>📐 刻槽形状对衍射的影响</h4>
        <p>光栅刻槽形状影响衍射效率分布：</p>
        <ol>
            <li><strong>三角形刻槽（闪耀光栅）</strong>：将大部分光能集中到特定衍射级</li>
            <li><strong>正弦形刻槽</strong>：产生较均匀的衍射效率分布</li>
            <li><strong>矩形刻槽</strong>：产生较强的高级次衍射</li>
            <li><strong>梯形刻槽</strong>：结合三角形和矩形的特点</li>
        </ol>
        <p>本模拟器使用<strong>钝角三角形刻槽</strong>，这是最常见的闪耀光栅设计。</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div class="formula-box">
        <h4>📊 分辨率与角色散</h4>
        <p><strong>分辨率 R</strong>：光栅分辨两个相近波长的能力</p>
        <p style="text-align: center;">R = λ/Δλ = mN</p>
        <p>其中N为有效刻线总数。</p>
        
        <p><strong>角色散</strong>：衍射角随波长的变化率</p>
        <p style="text-align: center;">dθ/dλ = m / (d cosθₘ)</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown('<h3 class="section-title">实验探索建议</h3>', unsafe_allow_html=True)
        
        st.markdown("""
        <div class="data-card">
        <h4>🎯 探索问题</h4>
        <ol>
            <li>调节刻槽角度，观察衍射效率如何变化？</li>
            <li>为什么有些衍射级会消失？</li>
            <li>光栅常数如何影响角色散？</li>
            <li>入射角变化时，衍射图样如何移动？</li>
            <li>波长变化时，衍射角如何变化？</li>
        </ol>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div class="data-card">
        <h4>🔬 高级探索</h4>
        <ol>
            <li>寻找最优刻槽角度配置</li>
            <li>观察多级衍射的干涉效应</li>
            <li>探索偏振对衍射的影响（理论）</li>
            <li>验证角色散公式</li>
            <li>设计特定分辨率的光栅</li>
        </ol>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div class="knowledge-card">
        <h4>💡 使用技巧</h4>
        <ul>
            <li>使用鼠标拖动旋转3D视图</li>
            <li>滚轮缩放视图</li>
            <li>双击重置视角</li>
            <li>图表工具栏功能：</li>
            <ul>
                <li>📷 保存为PNG图片</li>
                <li>🔍 缩放图表</li>
                <li>👆 平移图表</li>
                <li>⚡ 自动缩放</li>
                <li>🔄 重置缩放</li>
            </ul>
        </ul>
        </div>
        """, unsafe_allow_html=True)

# 底部信息
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #94a3b8; padding: 20px;">
    <p><strong>反射光栅模拟器</strong> | 物理光学教学工具 | 版本 5.0</p>
    <p>适用于中学及大学物理教学 | 通过交互式探索深入理解衍射光学</p>
</div>
""", unsafe_allow_html=True)
