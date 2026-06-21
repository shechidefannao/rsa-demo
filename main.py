# -*- coding: utf-8 -*-
"""
RSA 密码学算法可视化演示程序 - 手机优化版
适配 Android/iOS 手机显示
"""

import kivy
kivy.require('2.3.0')

from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.core.window import Window
from kivy.core.text import LabelBase
from kivy.clock import Clock
from kivy.metrics import dp
from kivy.graphics import Color, Rectangle
import threading
import random
import hashlib
import os

# ==========================================
# 中文字体配置
# ==========================================
FONT_NAME = 'ChineseFont'
if os.path.exists("C:/Windows/Fonts/msyh.ttc"):
    LabelBase.register(name=FONT_NAME, fn_regular="C:/Windows/Fonts/msyh.ttc")
elif os.path.exists("/system/fonts/DroidSansFallback.ttf"):
    LabelBase.register(name=FONT_NAME, fn_regular="/system/fonts/DroidSansFallback.ttf")
else:
    FONT_NAME = 'Roboto'

# ==========================================
# RSA 密码学核心算法
# ==========================================

def is_prime_miller_rabin(n, k=10):
    """Miller-Rabin 素性检测"""
    if n < 2: return False
    if n == 2 or n == 3: return True
    if n % 2 == 0: return False
    r, d = 0, n - 1
    while d % 2 == 0:
        r += 1
        d //= 2
    for _ in range(k):
        a = random.randrange(2, n - 1)
        x = pow(a, d, n)
        if x == 1 or x == n - 1: continue
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1: break
        else: return False
    return True

def generate_large_prime(bits=2048):
    """生成指定位数的随机大素数"""
    while True:
        p = random.getrandbits(bits)
        p |= (1 << bits - 1) | 1
        if is_prime_miller_rabin(p): return p

def extended_gcd(a, b):
    """扩展欧几里得算法"""
    if a == 0: return b, 0, 1
    gcd, x1, y1 = extended_gcd(b % a, a)
    x = y1 - (b // a) * x1
    y = x1
    return gcd, x, y

def mod_inverse(e, phi):
    """计算模逆元"""
    gcd, d, _ = extended_gcd(e % phi, phi)
    if gcd != 1: raise ValueError("模逆元不存在")
    return (d % phi + phi) % phi


# ==========================================
# 手机适配的 UI 组件
# ==========================================

class MobileButton(Button):
    """适配手机触摸的大按钮"""
    def __init__(self, **kwargs):
        kwargs.setdefault('font_name', FONT_NAME)
        kwargs.setdefault('font_size', '18sp')
        kwargs.setdefault('size_hint_y', None)
        kwargs.setdefault('height', dp(60))
        super().__init__(**kwargs)


class MobileTextInput(TextInput):
    """适配手机触摸的大输入框"""
    def __init__(self, **kwargs):
        kwargs.setdefault('font_name', FONT_NAME)
        kwargs.setdefault('font_size', '16sp')
        kwargs.setdefault('size_hint_y', None)
        kwargs.setdefault('height', dp(55))
        super().__init__(**kwargs)


class MobileLabel(Label):
    """适配手机的标签"""
    def __init__(self, **kwargs):
        kwargs.setdefault('font_name', FONT_NAME)
        kwargs.setdefault('font_size', '16sp')
        kwargs.setdefault('size_hint_y', None)
        kwargs.setdefault('height', dp(40))
        super().__init__(**kwargs)


# ==========================================
# 主页面 - 功能导航
# ==========================================

class MainScreen(Screen):
    """主页面 - 功能导航"""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        
        layout = BoxLayout(orientation='vertical', padding=dp(20), spacing=dp(15))
        
        # 标题
        title = Label(
            text='RSA 密码学\n可视化演示',
            font_name=FONT_NAME,
            font_size='28sp',
            bold=True,
            size_hint_y=None,
            height=dp(100),
            color=(0.2, 0.4, 0.8, 1)
        )
        layout.add_widget(title)
        
        # 功能按钮
        btn_layout = BoxLayout(orientation='vertical', spacing=dp(15))
        
        btn_key = MobileButton(
            text='🔑 生成密钥',
            background_color=(0.2, 0.6, 0.8, 1),
            on_release=self._go_to_key
        )
        btn_layout.add_widget(btn_key)
        
        btn_enc = MobileButton(
            text='🔒 加密演示',
            background_color=(0.8, 0.4, 0.2, 1),
            on_release=self._go_to_encrypt
        )
        btn_layout.add_widget(btn_enc)
        
        btn_dec = MobileButton(
            text='🔓 解密演示',
            background_color=(0.4, 0.8, 0.2, 1),
            on_release=self._go_to_decrypt
        )
        btn_layout.add_widget(btn_dec)
        
        btn_tool = MobileButton(
            text='🔧 工具箱',
            background_color=(0.6, 0.6, 0.6, 1),
            on_release=self._go_to_tools
        )
        btn_layout.add_widget(btn_tool)
        
        layout.add_widget(btn_layout)
        
        # 说明
        info = Label(
            text='点击上方按钮进入对应功能\n支持 4096-bit RSA 密钥',
            font_name=FONT_NAME,
            font_size='14sp',
            color=(0.5, 0.5, 0.5, 1),
            size_hint_y=None,
            height=dp(60)
        )
        layout.add_widget(info)
        
        self.add_widget(layout)
    
    def _go_to_key(self, instance):
        self.manager.current = 'key'
    
    def _go_to_encrypt(self, instance):
        self.manager.current = 'encrypt'
    
    def _go_to_decrypt(self, instance):
        self.manager.current = 'decrypt'
    
    def _go_to_tools(self, instance):
        self.manager.current = 'tools'


# ==========================================
# 密钥生成页面
# ==========================================

class KeyScreen(Screen):
    """密钥生成页面"""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'key'
        
        layout = BoxLayout(orientation='vertical', padding=dp(15), spacing=dp(10))
        
        # 返回按钮
        back_btn = MobileButton(
            text='← 返回主页',
            background_color=(0.5, 0.5, 0.5, 1),
            size_hint_y=None,
            height=dp(50),
            on_release=self._go_back
        )
        layout.add_widget(back_btn)
        
        # 标题
        title = MobileLabel(
            text='🔑 RSA 密钥生成',
            font_size='22sp',
            bold=True,
            color=(0.2, 0.4, 0.8, 1)
        )
        layout.add_widget(title)
        
        # 密钥位数选择
        bits_layout = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(10))
        bits_label = MobileLabel(text='密钥位数:', size_hint_x=0.3)
        self.bits_2048 = MobileButton(
            text='2048',
            size_hint_x=0.35,
            background_color=(0.3, 0.7, 0.3, 1)
        )
        self.bits_4096 = MobileButton(
            text='4096',
            size_hint_x=0.35,
            background_color=(0.2, 0.6, 0.8, 1)
        )
        self.bits_2048.bind(on_release=lambda x: self._select_bits(2048))
        self.bits_4096.bind(on_release=lambda x: self._select_bits(4096))
        bits_layout.add_widget(bits_label)
        bits_layout.add_widget(self.bits_2048)
        bits_layout.add_widget(self.bits_4096)
        layout.add_widget(bits_layout)
        
        self.selected_bits = 4096
        
        # 生成按钮
        self.gen_btn = MobileButton(
            text='🚀 开始生成密钥',
            background_color=(0.2, 0.6, 0.8, 1),
            on_release=self.start_generation
        )
        layout.add_widget(self.gen_btn)
        
        # 状态显示
        self.status_label = MobileLabel(
            text='状态: 等待生成',
            color=(0.5, 0.5, 0.5, 1)
        )
        layout.add_widget(self.status_label)
        
        # 密钥信息显示区（可滚动）
        scroll = ScrollView(size_hint_y=0.6)
        self.key_info = TextInput(
            multiline=True,
            readonly=True,
            allow_copy=True,
            cursor_blink=False,
            font_name=FONT_NAME,
            font_size='14sp',
            background_color=(0.95, 0.95, 0.95, 1),
            foreground_color=(0.1, 0.1, 0.1, 1),
            text='密钥信息将在此显示...'
        )
        scroll.add_widget(self.key_info)
        layout.add_widget(scroll)
        
        self.add_widget(layout)
        
        # RSA 参数
        self.e = 65537
        self.p = self.q = self.n = self.phi = self.d = None
    
    def _select_bits(self, bits):
        self.selected_bits = bits
        if bits == 2048:
            self.bits_2048.background_color = (0.3, 0.7, 0.3, 1)
            self.bits_4096.background_color = (0.5, 0.5, 0.5, 1)
        else:
            self.bits_2048.background_color = (0.5, 0.5, 0.5, 1)
            self.bits_4096.background_color = (0.2, 0.6, 0.8, 1)
    
    def start_generation(self, instance):
        self.status_label.text = f'状态: 正在生成 {self.selected_bits}-bit 密钥...'
        self.status_label.color = (1, 0.5, 0, 1)
        self.gen_btn.disabled = True
        self.key_info.text = '正在生成大素数，请耐心等待...'
        
        threading.Thread(target=self._generate_thread, daemon=True).start()
    
    def _generate_thread(self):
        try:
            bits_per_prime = self.selected_bits // 2
            self.p = generate_large_prime(bits_per_prime)
            self.q = generate_large_prime(bits_per_prime)
            self.n = self.p * self.q
            self.phi = (self.p - 1) * (self.q - 1)
            self.d = mod_inverse(self.e, self.phi)
            
            Clock.schedule_once(lambda dt: self._update_success())
        except Exception as e:
            Clock.schedule_once(lambda dt: self._update_error(str(e)))
    
    def _update_success(self):
        self.status_label.text = f'状态: {self.selected_bits}-bit 密钥生成成功！'
        self.status_label.color = (0, 0.7, 0, 1)
        self.gen_btn.disabled = False
        
        # 显示密钥信息
        info = f'✅ 密钥生成成功 ({self.selected_bits} bits)\n\n'
        info += f'公钥指数 e: {self.e}\n\n'
        info += f'素数 p ({self.p.bit_length()} bits):\n{self.p}\n\n'
        info += f'素数 q ({self.q.bit_length()} bits):\n{self.q}\n\n'
        info += f'模数 n ({self.n.bit_length()} bits):\n{self.n}\n\n'
        info += f'私钥 d ({self.d.bit_length()} bits):\n{self.d}\n\n'
        info += f'欧拉函数 φ(n):\n{self.phi}'
        
        self.key_info.text = info
        
        # 保存到 app
        app = App.get_running_app()
        app.e = self.e
        app.p = self.p
        app.q = self.q
        app.n = self.n
        app.d = self.d
        app.phi = self.phi
    
    def _update_error(self, error):
        self.status_label.text = f'状态: 生成失败'
        self.status_label.color = (1, 0, 0, 1)
        self.gen_btn.disabled = False
        self.key_info.text = f'❌ 错误: {error}'
    
    def _go_back(self, instance):
        self.manager.current = 'main'


# ==========================================
# 加密演示页面
# ==========================================

class EncryptScreen(Screen):
    """加密演示页面"""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'encrypt'
        
        layout = BoxLayout(orientation='vertical', padding=dp(15), spacing=dp(10))
        
        # 返回按钮
        back_btn = MobileButton(
            text='← 返回主页',
            background_color=(0.5, 0.5, 0.5, 1),
            size_hint_y=None,
            height=dp(50),
            on_release=self._go_back
        )
        layout.add_widget(back_btn)
        
        # 标题
        title = MobileLabel(
            text='🔒 RSA 加密演示',
            font_size='22sp',
            bold=True,
            color=(0.8, 0.4, 0.2, 1)
        )
        layout.add_widget(title)
        
        # 明文输入
        plaintext_label = MobileLabel(text='请输入明文:')
        layout.add_widget(plaintext_label)
        
        self.plaintext_input = MobileTextInput(
            hint_text='支持中文、特殊字符、多行文本',
            multiline=True,
            size_hint_y=None,
            height=dp(120)
        )
        layout.add_widget(self.plaintext_input)
        
        # 加密按钮
        self.enc_btn = MobileButton(
            text='🔒 执行加密',
            background_color=(0.8, 0.4, 0.2, 1),
            on_release=self.do_encrypt
        )
        layout.add_widget(self.enc_btn)
        
        # 结果显示区
        result_label = MobileLabel(text='加密结果:')
        layout.add_widget(result_label)
        
        scroll = ScrollView(size_hint_y=0.4)
        self.result_output = TextInput(
            multiline=True,
            readonly=True,
            allow_copy=True,
            cursor_blink=False,
            font_name=FONT_NAME,
            font_size='14sp',
            background_color=(0.1, 0.1, 0.1, 1),
            foreground_color=(0, 1, 0, 1),
            text='加密过程将在此显示...'
        )
        scroll.add_widget(self.result_output)
        layout.add_widget(scroll)
        
        self.add_widget(layout)
    
    def do_encrypt(self, instance):
        plaintext = self.plaintext_input.text
        app = App.get_running_app()
        
        if not plaintext:
            self.result_output.text = '❌ 请输入明文！'
            return
        
        if not app.n:
            self.result_output.text = '❌ 请先在密钥页面生成密钥！'
            return
        
        try:
            msg_bytes = plaintext.encode('utf-8')
            m = int.from_bytes(msg_bytes, 'big')
            
            if m >= app.n:
                self.result_output.text = f'❌ 明文过长！\n明文: {m.bit_length()} bits\n模数: {app.n.bit_length()} bits\n请缩短明文或使用更大密钥'
                return
            
            c = pow(m, app.e, app.n)
            
            result = f'✅ 加密成功！\n\n'
            result += f'明文: {repr(plaintext)[:50]}...\n\n'
            result += f'UTF-8 字节: {len(msg_bytes)} bytes\n\n'
            result += f'明文整数 m:\n{m}\n\n'
            result += f'加密公式: c = m^e mod n\n\n'
            result += f'密文 c ({c.bit_length()} bits):\n{c}'
            
            self.result_output.text = result
            
            # 保存密文到 app
            app.last_ciphertext = c
            
        except Exception as e:
            self.result_output.text = f'❌ 加密失败: {e}'
    
    def _go_back(self, instance):
        self.manager.current = 'main'


# ==========================================
# 解密演示页面
# ==========================================

class DecryptScreen(Screen):
    """解密演示页面"""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'decrypt'
        
        layout = BoxLayout(orientation='vertical', padding=dp(15), spacing=dp(10))
        
        # 返回按钮
        back_btn = MobileButton(
            text='← 返回主页',
            background_color=(0.5, 0.5, 0.5, 1),
            size_hint_y=None,
            height=dp(50),
            on_release=self._go_back
        )
        layout.add_widget(back_btn)
        
        # 密文输入（去掉标签）
        self.cipher_input = MobileTextInput(
            hint_text='输入密文（纯数字）',
            multiline=False
        )
        layout.add_widget(self.cipher_input)
        
        # 私钥输入（去掉标签）
        self.d_input = MobileTextInput(
            hint_text='输入私钥，留空使用默认',
            multiline=False
        )
        layout.add_widget(self.d_input)
        
        # 模数输入（去掉标签）
        self.n_input = MobileTextInput(
            hint_text='输入模数，留空使用默认',
            multiline=False
        )
        layout.add_widget(self.n_input)
        
        # 解密按钮
        self.dec_btn = MobileButton(
            text='🔓 执行解密',
            background_color=(0.4, 0.8, 0.2, 1),
            on_release=self.do_decrypt
        )
        layout.add_widget(self.dec_btn)
        
        # 结果显示（加大）
        scroll = ScrollView(size_hint_y=0.5)
        self.result_output = TextInput(
            multiline=True,
            readonly=True,
            allow_copy=True,
            cursor_blink=False,
            font_name=FONT_NAME,
            font_size='14sp',
            background_color=(0.1, 0.1, 0.1, 1),
            foreground_color=(0, 1, 0, 1),
            text='解密结果将在此显示...'
        )
        scroll.add_widget(self.result_output)
        layout.add_widget(scroll)
        
        self.add_widget(layout)
        
        # 自动填充上次密文
        Clock.schedule_once(self._auto_fill)
    
    def _auto_fill(self, dt):
        app = App.get_running_app()
        if hasattr(app, 'last_ciphertext') and app.last_ciphertext:
            self.cipher_input.text = str(app.last_ciphertext)
        if app.d:
            self.d_input.text = str(app.d)
        if app.n:
            self.n_input.text = str(app.n)
    
    def do_decrypt(self, instance):
        c_text = self.cipher_input.text.strip()
        d_text = self.d_input.text.strip()
        n_text = self.n_input.text.strip()
        
        app = App.get_running_app()
        
        if not c_text:
            self.result_output.text = '❌ 请输入密文！'
            return
        
        try:
            c = int(c_text)
            d = int(d_text) if d_text else app.d
            n = int(n_text) if n_text else app.n
            
            if not d or not n:
                self.result_output.text = '❌ 请先生成密钥或输入私钥和模数！'
                return
            
            m = pow(c, d, n)
            byte_len = (m.bit_length() + 7) // 8
            msg_bytes = m.to_bytes(byte_len, 'big')
            plaintext = msg_bytes.decode('utf-8')
            
            result = f'✅ 解密成功！\n\n'
            result += f'密文 c: {c}\n\n'
            result += f'解密公式: m = c^d mod n\n\n'
            result += f'明文整数 m:\n{m}\n\n'
            result += f'还原明文:\n【{plaintext}】'
            
            self.result_output.text = result
            
        except ValueError:
            self.result_output.text = '❌ 输入格式错误！密文必须是纯数字'
        except Exception as e:
            self.result_output.text = f'❌ 解密失败: {e}'
    
    def _go_back(self, instance):
        self.manager.current = 'main'


# ==========================================
# 工具箱页面
# ==========================================

class ToolsScreen(Screen):
    """工具箱页面"""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'tools'
        
        layout = BoxLayout(orientation='vertical', padding=dp(15), spacing=dp(10))
        
        # 返回按钮
        back_btn = MobileButton(
            text='← 返回主页',
            background_color=(0.5, 0.5, 0.5, 1),
            size_hint_y=None,
            height=dp(50),
            on_release=self._go_back
        )
        layout.add_widget(back_btn)
        
        # 标题
        title = MobileLabel(
            text='🔧 工具箱',
            font_size='22sp',
            bold=True,
            color=(0.6, 0.6, 0.6, 1)
        )
        layout.add_widget(title)
        
        # 输入框
        input_label = MobileLabel(text='输入内容:')
        layout.add_widget(input_label)
        
        self.tool_input = MobileTextInput(
            hint_text='输入文本、十进制或十六进制',
            multiline=False
        )
        layout.add_widget(self.tool_input)
        
        # 功能按钮网格
        btn_grid = GridLayout(cols=2, spacing=dp(10), size_hint_y=None, height=dp(180))
        
        btn_md5 = MobileButton(
            text='MD5',
            background_color=(0.8, 0.3, 0.3, 1),
            on_release=lambda x: self.hash_query('md5')
        )
        btn_grid.add_widget(btn_md5)
        
        btn_sha = MobileButton(
            text='SHA-256',
            background_color=(0.3, 0.8, 0.3, 1),
            on_release=lambda x: self.hash_query('sha256')
        )
        btn_grid.add_widget(btn_sha)
        
        btn_utf8 = MobileButton(
            text='UTF-8转Int',
            background_color=(0.3, 0.3, 0.8, 1),
            on_release=lambda x: self.hash_query('utf8')
        )
        btn_grid.add_widget(btn_utf8)
        
        btn_dec2hex = MobileButton(
            text='Dec→Hex',
            background_color=(0.8, 0.6, 0.2, 1),
            on_release=lambda x: self.hash_query('dec2hex')
        )
        btn_grid.add_widget(btn_dec2hex)
        
        btn_hex2dec = MobileButton(
            text='Hex→Dec',
            background_color=(0.6, 0.8, 0.2, 1),
            on_release=lambda x: self.hash_query('hex2dec')
        )
        btn_grid.add_widget(btn_hex2dec)
        
        btn_clear = MobileButton(
            text='清空',
            background_color=(0.5, 0.5, 0.5, 1),
            on_release=lambda x: self._clear()
        )
        btn_grid.add_widget(btn_clear)
        
        layout.add_widget(btn_grid)
        
        # 结果显示
        result_label = MobileLabel(text='结果:')
        layout.add_widget(result_label)
        
        scroll = ScrollView(size_hint_y=0.35)
        self.tool_result = TextInput(
            multiline=True,
            readonly=True,
            allow_copy=True,
            cursor_blink=False,
            font_name=FONT_NAME,
            font_size='14sp',
            background_color=(0.1, 0.1, 0.1, 1),
            foreground_color=(0, 1, 0, 1),
            text='结果将在此显示...'
        )
        scroll.add_widget(self.tool_result)
        layout.add_widget(scroll)
        
        self.add_widget(layout)
    
    def _clear(self):
        self.tool_input.text = ''
        self.tool_result.text = '结果将在此显示...'
    
    def hash_query(self, algo):
        text = self.tool_input.text
        if not text:
            self.tool_result.text = '❌ 请输入内容！'
            return
        
        try:
            if algo == 'utf8':
                msg_bytes = text.encode('utf-8')
                int_val = int.from_bytes(msg_bytes, 'big')
                self.tool_result.text = f'UTF-8 → 整数:\n\n原文: {text}\n\n整数: {int_val}'
                
            elif algo == 'dec2hex':
                dec_val = int(text)
                hex_val = hex(dec_val)
                self.tool_result.text = f'十进制 → 十六进制:\n\n十进制: {dec_val}\n\n十六进制: {hex_val}'
                
            elif algo == 'hex2dec':
                hex_val = text.strip().lower()
                if hex_val.startswith('0x'):
                    hex_val = hex_val[2:]
                dec_val = int(hex_val, 16)
                self.tool_result.text = f'十六进制 → 十进制:\n\n十六进制: 0x{hex_val}\n\n十进制: {dec_val}'
                
            else:
                h = hashlib.new(algo)
                h.update(text.encode('utf-8'))
                self.tool_result.text = f'{algo.upper()} 哈希:\n\n{h.hexdigest()}'
                
        except ValueError as e:
            self.tool_result.text = f'❌ 输入格式错误！\n\n{e}'
        except Exception as e:
            self.tool_result.text = f'❌ 错误: {e}'
    
    def _go_back(self, instance):
        self.manager.current = 'main'


# ==========================================
# 主应用
# ==========================================

class RSAMobileApp(App):
    """RSA 密码学手机应用"""
    
    # RSA 参数（全局共享）
    e = 65537
    p = q = n = phi = d = None
    last_ciphertext = None
    
    def build(self):
        self.title = 'RSA 密码学'
        
        # 设置窗口大小（模拟手机屏幕）
        Window.size = (360, 640)
        Window.clearcolor = (0.95, 0.95, 0.95, 1)
        
        # 创建页面管理器
        sm = ScreenManager()
        sm.add_widget(MainScreen(name='main'))
        sm.add_widget(KeyScreen(name='key'))
        sm.add_widget(EncryptScreen(name='encrypt'))
        sm.add_widget(DecryptScreen(name='decrypt'))
        sm.add_widget(ToolsScreen(name='tools'))
        
        return sm


if __name__ == '__main__':
    RSAMobileApp().run()