import tkinter as tk
import random
from tkinter import messagebox
from tkinter import ttk  
import pygame
import os 
import math

pygame.mixer.init()


VALID_CHOICES = [1, 2, 3, 4, 6]
SPUN_CHOICES = [] 

SOUND_SPIN = 'hoi_hop.mp3'
SOUND_WIN = 'bung_no.mp3'
VIDEO_FILE = 'demo.mp4' 
CONFIG_FILE = 'system.dat'  

FLASH_COLORS = ["#ff0000", "#00ff00", "#0000ff", "#ff00ff", "#ffff00", "#00ffff"]
WHEEL_COLORS = ["#ff4500", "#ffd700", "#1e90ff", "#32cd32", "#9400d3", "#ff69b4"]

marquee_text = "🔥 VÒNG QUAY BÁNH XE QUAY MAY MẮN  - Nhóm  LÊN TIẾP THEO? 🔥 "
marquee_job = None
total_countdown_time = 21  
current_angle = 0
target_winner = None  


confetti_particles = []

def play_sound(file_path, loop=0):
    if os.path.exists(file_path):
        try:
            pygame.mixer.music.load(file_path)
            pygame.mixer.music.play(loop)
        except Exception as e:
            print(f"Lỗi âm thanh: {e}")

def stop_sound():
    try:
        pygame.mixer.music.stop()
    except:
        pass

def update_marquee():
    global marquee_text, marquee_job
    marquee_text = marquee_text[1:] + marquee_text[0]
    lbl_title.config(text=marquee_text)
    marquee_job = root.after(140, update_marquee)

def draw_wheel(angle_offset=0):
    canvas.delete("all")
    available_choices = [x for x in VALID_CHOICES if x not in SPUN_CHOICES]
    
    if not available_choices:
        canvas.create_oval(10, 10, 210, 210, fill="#7f8c8d", width=3)
        canvas.create_text(110, 110, text="🏁 END", font=("Helvetica", 16, "bold"), fill="white")
        return

    num_slices = len(available_choices)
    slice_angle = 360 / num_slices

    for i, choice in enumerate(available_choices):
        start_a = angle_offset + (i * slice_angle)
        canvas.create_arc(10, 10, 210, 210, start=start_a, extent=slice_angle, 
                          fill=WHEEL_COLORS[choice % len(WHEEL_COLORS)], outline="white", width=2)
    
        mid_angle = math.radians(start_a + slice_angle / 2)
        text_x = 110 + 65 * math.cos(mid_angle)
        text_y = 110 - 65 * math.sin(mid_angle)
        canvas.create_text(text_x, text_y, text=f"N{choice}", font=("Helvetica", 14, "bold"), fill="black")

    canvas.create_oval(95, 95, 125, 125, fill="white", outline="black", width=2)
    canvas.create_polygon(110, 0, 100, 20, 120, 20, fill="red", outline="black")

def get_weighted_choice():
    available_choices = [x for x in VALID_CHOICES if x not in SPUN_CHOICES]
    if not available_choices:
        return None
        
    weights_dict = {}
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, 'r') as f:
                for line in f:
                    if ':' in line:
                        parts = line.strip().split(':')
                        group_num = int(parts[0].replace('N', ''))
                        weight_val = int(parts[1])
                        weights_dict[group_num] = weight_val
        except:
            pass

    pool = []
    for choice in available_choices:
        weight = weights_dict.get(choice, 10)
        pool.extend([choice] * weight)
        
    return random.choice(pool) if pool else random.choice(available_choices)

def start_video_phase():
    available_choices = [x for x in VALID_CHOICES if x not in SPUN_CHOICES]
    if not available_choices:
        show_farewell_screen()
        return

    btn_spin.pack_forget()  
    progress_bar.pack(pady=10, fill=tk.X, padx=50)
    progress_bar['value'] = 100 
    update_marquee()
    
    if os.path.exists(VIDEO_FILE):
        try:
            os.startfile(VIDEO_FILE) 
        except Exception as e:
            print(f"Không thể mở video: {e}")
    else:
        messagebox.showwarning("Thiếu Video", f"Không tìm thấy file {VIDEO_FILE}! Vẫn sẽ đếm ngược 21s.")

    countdown_smooth(total_countdown_time * 10)

def countdown_smooth(ticks_left):
    global current_angle
    if ticks_left > 0:
        seconds_display = (ticks_left + 9) // 10
        current_angle = (current_angle + 3) % 360  
        draw_wheel(current_angle)

        if seconds_display <= 5:
            lbl_center_info.config(text=f"{seconds_display}", fg=random.choice(FLASH_COLORS), font=("Helvetica", 28, "bold"))
        else:
            lbl_center_info.config(text=f"{seconds_display}", fg="#20b2aa", font=("Helvetica", 24, "bold"))
            
        progress_percent = (ticks_left / (total_countdown_time * 10)) * 100
        progress_bar['value'] = progress_percent
        root.after(100, countdown_smooth, ticks_left - 1)
    else:
        progress_bar.pack_forget()
        if marquee_job:
            root.after_cancel(marquee_job)
        start_spin()

def start_spin():
    global target_winner  
    lbl_center_info.config(fg="black", text="QUAY!", font=("Helvetica", 20, "bold"))
    lbl_title.config(text="🎲 BÁNH XE ĐANG QUAY ... 🎲", fg="#ff4500", font=("Helvetica", 15, "bold"))
    play_sound(SOUND_SPIN, loop=-1)
    
    target_winner = get_weighted_choice()
    spin_wheel_smooth(steps_left=80, current_speed=40.0)

def spin_wheel_smooth(steps_left, current_speed):
    global current_angle, target_winner 
    current_angle = (current_angle + current_speed) % 360
    draw_wheel(current_angle)
    
    if steps_left > 0:
        if steps_left < 45:
            next_speed = current_speed * 0.925  
        else:
            next_speed = current_speed  
            
        if next_speed < 5:
            next_delay = int(30 + (5 - next_speed) * 20)  
        else:
            next_delay = 15
            
        if next_speed < 0.5 and steps_left > 5:
            next_speed = 0.5
            
        root.after(next_delay, spin_wheel_smooth, steps_left - 1, next_speed)
    else:
        available_choices = [x for x in VALID_CHOICES if x not in SPUN_CHOICES]
        num_slices = len(available_choices)
        slice_angle = 360 / num_slices
        
        if target_winner in available_choices:
            win_idx = available_choices.index(target_winner)
        else:
            win_idx = 0
            target_winner = available_choices[0]

        current_angle = (90 - (win_idx * slice_angle) - (slice_angle / 2)) % 360
        draw_wheel(current_angle)

        SPUN_CHOICES.append(target_winner)
        finalize_result(target_winner)

def finalize_result(final_num):
    stop_sound()
    play_sound(SOUND_WIN)
    
    lbl_center_info.config(text=f"NHÓM {final_num}", fg="red", font=("Helvetica", 22, "bold"))
    root.config(bg="#e60000")
    lbl_title.config(bg="#e60000", fg="#ffffff", text="🎉 KẾT QUẢ CHẤN ĐỘNG 🎉", font=("Helvetica", 22, "bold"))
    canvas.config(bg="#e60000", highlightbackground="#e60000")
    
    celebrate_effect(counter=0)
    

    create_confetti()
    animate_confetti()
    
    root.attributes('-topmost', True)
    root.attributes('-topmost', False) 
    
    messages = [
        ("🚨 TÍN HIỆU VŨ TRỤ!", f"TÍN HIỆU VŨ TRỤ ĐÃ GỌI TÊN NHÓM {final_num}!\nChuẩn bị tinh thần 'lên thớt' nhận hộp quà tử thần của môn IT205 nào! ☠️"),
        ("🔥 QUÁ DỮ DẰN!", f"QUÁ DỮ DẰN! NHÓM {final_num} TRÚNG GIẢI ĐẶC BIỆT!\nMón quà bùng nổ từ Nhóm 5 giúp cả nhóm tỉnh táo bảo vệ project! 🎁"),
        ("😱 CÚ SỐC ĐẦU ĐỜI!!!", f"CÚ SỐC ĐẦU ĐỜI TIẾT CUỐI MÔN PYTHON!!!\nNhóm 5 đã vô tình nhắm trúng NHÓM {final_num}. Chúc các bạn giữ vững phong độ qua môn! 🥀"),
        ("💥 BÙÙÙM!!!", f"💥 BÙÙÙM!!! 'HỘP QUÀ TỬ THẦN' RƠI THẲNG VÀO ĐẦU NHÓM {final_num}!\nNé thế nào được vòng quay định mệnh của IT205 đây các chiến thần! 💐")
    ]
    
    chosen_title, chosen_message = random.choice(messages)
    root.after(600, lambda: show_victory_box(chosen_title, chosen_message))

def celebrate_effect(counter):
    if counter < 12:  
        current_bg = random.choice(["#e60000", "#ffcc00", "#00ff00", "#0000ff", "#ff00ff"])
        current_fg = "#ffffff" if current_bg != "#ffcc00" else "#e60000"
        root.config(bg=current_bg)
        lbl_title.config(bg=current_bg, fg=current_fg)
        canvas.config(bg=current_bg, highlightbackground=current_bg)
        root.after(80, celebrate_effect, counter + 1)


def create_confetti():
    global confetti_particles
    confetti_particles = []
    emojis = ["🎉", "✨", "💥", "🥳", "🎁", "⭐"]
    for _ in range(35):
        particle = {
            'x': random.randint(10, 210),
            'y': random.randint(-50, 0),
            'speed': random.randint(3, 7),
            'text': random.choice(emojis),
            'font_size': random.randint(12, 18)
        }
        confetti_particles.append(particle)

def animate_confetti():
    global confetti_particles

    if root.cget("bg") != "#f0f8ff" and confetti_particles:
        draw_wheel(current_angle) 
        
  
        for p in confetti_particles:
            p['y'] += p['speed']
            canvas.create_text(p['x'], p['y'], text=p['text'], font=("Helvetica", p['font_size']))
           
            if p['y'] > 220:
                p['y'] = random.randint(-30, 0)
                p['x'] = random.randint(10, 210)
                
        root.after(40, animate_confetti)

def show_victory_box(title, msg):
    messagebox.showinfo(title, msg)
    show_farewell_screen()

def show_farewell_screen():
    global confetti_particles
    confetti_particles = [] 
    canvas.pack_forget()
    lbl_center_info.pack_forget()
    btn_spin.pack_forget()
    
    root.config(bg="#111111")  
    lbl_title.config(
        text="✨ KHÉP LẠI HÀNH TRÌNH MINI PROJECT IT205 ✨", 
        bg="#111111", 
        fg="#00ffcc", 
        font=("Helvetica", 16, "bold")
    )
    
    farewell_message = (
        "Cảm ơn Thầy Sang đã luôn tận tâm chèo lái và đồng hành\n"
        "Cùng tụi em qua từng dòng code, từng buổi debug căng thẳng.\n\n"
        "Chặng đường Mini Project Python đã chính thức khép lại,\n"
        "Nhưng những bài học về tư duy và tinh thần đồng đội sẽ còn mãi.\n\n"
        "Mến chúc Thầy luôn dồi dào sức khỏe, tràn đầy nhiệt huyết!\n"
        "Chúc toàn thể chiến thần IT205 luôn giữ vững ngọn lửa đam mê,\n"
    )
    
    lbl_wish = tk.Label(
        root, 
        text=farewell_message, 
        font=("Helvetica", 12, "bold"), 
        bg="#111111", 
        fg="#ffffff",
        justify="center",
        pady=10
    )
    lbl_wish.pack(pady=15)
    
    def neon_effect():
        if lbl_wish.winfo_exists():
            lbl_wish.config(fg=random.choice(["#00ffcc", "#ff00ff", "#ffff00", "#00ff00", "#ffffff"]))
            root.after(400, neon_effect)
            
    neon_effect()
    
    btn_reset_all = tk.Button(root, text="🔄 Chơi Lượt Mới (Reset Vòng Quay)", font=("Helvetica", 12, "bold"),
                              command=lambda: reset_entire_program(lbl_wish, btn_reset_all),
                              bg="#00ffcc", fg="#111111", activebackground="#00b386")
    btn_reset_all.pack(pady=15)

def reset_entire_program(wish_label, reset_btn):
    wish_label.pack_forget()
    reset_btn.pack_forget()
    SPUN_CHOICES.clear() 
    canvas.pack(pady=5)
    lbl_center_info.pack(pady=5)
    reset_ui()

def reset_ui():
    global marquee_text
    root.config(bg="#f0f8ff")
    canvas.config(bg="#f0f8ff", highlightbackground="#f0f8ff")
    
    marquee_text = "🔥 Nhóm Tiếp Theo Là ? 🔥 "
    lbl_title.config(text="🎁 HỘP QUÀ Của Nhóm 5 🎁", bg="#f0f8ff", fg="#ff0000", font=("Helvetica", 22, "bold"))
    lbl_center_info.config(text="SẴN SÀNG", font=("Helvetica", 16, "bold"), fg="black")
    btn_spin.config(text="🎬 Xem Video!", bg="#ff4500", fg="white", font=("Helvetica", 14, "bold"))
        
    draw_wheel(current_angle)
    btn_spin.pack(pady=15)

root = tk.Tk()
root.title("Bánh Xe MAY MẮN   -  IT205 Python Mini Project")
root.geometry("580x480")  
root.config(bg="#f0f8ff") 

lbl_title = tk.Label(root, text="🎁 HỘP QUÀ MAY MẮN  🎁", font=("Helvetica", 22, "bold"), bg="#f0f8ff", fg="#ff0000")
lbl_title.pack(pady=15)

canvas = tk.Canvas(root, width=220, height=220, bg="#f0f8ff", highlightthickness=0)
canvas.pack(pady=5)

lbl_center_info = tk.Label(root, text="SẴN SÀNG", font=("Helvetica", 16, "bold"), bg="#f0f8ff", fg="black")
lbl_center_info.pack(pady=5)

style = ttk.Style()
style.theme_use('default')
style.configure("TProgressbar", thickness=12, foreground='#ff4500', background='#ff4500')
progress_bar = ttk.Progressbar(root, style="TProgressbar", orient="horizontal", mode="determinate")

btn_spin = tk.Button(root, text="🎬 Xem Video !", font=("Helvetica", 14, "bold"), 
                     command=start_video_phase, bg="#ff4500", fg="white", 
                     activebackground="#8b0000", cursor="hand2", width=25, height=2,
                     bd=3, relief="raised")
btn_spin.pack(pady=15)

draw_wheel()
root.mainloop()