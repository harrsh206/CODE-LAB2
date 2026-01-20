import tkinter as tk
from tkinter import ttk, messagebox
import requests
import random
import pygame
from PIL import Image, ImageTk
from io import BytesIO

# --- Constants & Styling ---
POKEDEX_RED = "#DC0A2D"
SCREEN_TEAL = "#E8F8F5"
DARK_CONSOLE = "#222222"
LED_BLUE = "#1976D2"

TYPE_COLORS = {
    "fire": "#F08030", "water": "#6890F0", "grass": "#78C850", 
    "electric": "#F8D030", "ice": "#98D8D8", "fighting": "#C03028",
    "poison": "#A040A0", "ground": "#E0C068", "flying": "#A890F0",
    "psychic": "#F85888", "bug": "#A8B820", "rock": "#B8A038",
    "ghost": "#705898", "dragon": "#7038F8", "steel": "#B8B8D0",
    "fairy": "#EE99AC", "normal": "#A8A878", "dark": "#705848"
}

class PokeAPI:
    """Centralized logic for API communication."""
    BASE_URL = "https://pokeapi.co/api/v2"

    @staticmethod
    def get_pokemon(identifier):
        response = requests.get(f"{PokeAPI.BASE_URL}/pokemon/{identifier}")
        response.raise_for_status()
        return response.json()

    @staticmethod
    def get_species(url):
        response = requests.get(url)
        response.raise_for_status()
        return response.json()

class PokedexPro:
    def __init__(self, root):
        self.root = root
        self.root.title("PokéDex PRO")
        self.root.geometry("480x950")
        self.root.configure(bg=POKEDEX_RED)

        # --- Set Window Logo (Icon) ---
        try:
            icon_url = "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/items/poke-ball.png"
            icon_res = requests.get(icon_url)
            icon_img = Image.open(BytesIO(icon_res.content))
            self.window_icon = ImageTk.PhotoImage(icon_img)
            self.root.iconphoto(False, self.window_icon)
        except:
            pass

        # State management
        self.current_main_img = None
        self.evo_icons = []
        
        self._setup_audio()
        self.main_container = tk.Frame(self.root, bg=POKEDEX_RED)
        self.show_boot_screen()

    def _setup_audio(self):
        try:
            pygame.mixer.init()
        except:
            print("Audio hardware unavailable.")

    # --- UI Phase 1: Boot Sequence ---

    def show_boot_screen(self):
        """Displays the initial 'Lens' startup screen."""
        self.boot_frame = tk.Frame(self.root, bg=POKEDEX_RED)
        self.boot_frame.pack(fill="both", expand=True)

        canvas = tk.Canvas(self.boot_frame, width=480, height=300, bg=POKEDEX_RED, highlightthickness=0)
        canvas.pack(pady=(100, 20))
        canvas.create_oval(140, 50, 340, 250, fill=LED_BLUE, outline="white", width=8) 
        canvas.create_oval(175, 85, 210, 120, fill="#64B5F6", outline="") 

        tk.Label(self.boot_frame, text="POKÉDEX PRO", font=("Impact", 45), bg=POKEDEX_RED, fg="white").pack()
        
        self.start_btn = tk.Button(self.boot_frame, text="INITIALIZE SYSTEM", font=("Fixedsys", 14),
                                   command=self.run_loading_bar, bg="#333", fg="#00FF00", padx=20)
        self.start_btn.pack(pady=40)

        self.status_lbl = tk.Label(self.boot_frame, text="STANDING BY", font=("Courier", 10), bg=POKEDEX_RED, fg="white")
        self.status_lbl.pack()

    def run_loading_bar(self):
        self.start_btn.pack_forget()
        bar = ttk.Progressbar(self.boot_frame, length=300, mode='determinate')
        bar.pack(pady=10)
        
        def step(v):
            if v <= 100:
                bar['value'] = v
                msg = "Loading..."
                if v > 30: msg = "Connecting to Satellite..."
                if v > 70: msg = "Syncing Database..."
                self.status_lbl.config(text=msg)
                self.root.after(20, lambda: step(v + 2))
            else:
                self.boot_frame.destroy()
                self.build_interface()
        step(0)

    # --- UI Phase 2: Main Interface ---

    def build_interface(self):
        """Creates the primary functional Pokedex UI."""
        self.main_container.pack(fill="both", expand=True)

        # 1. THE SCREEN
        screen_border = tk.Frame(self.main_container, bg="#333", padx=10, pady=10, relief="sunken", bd=5)
        screen_border.pack(padx=20, pady=15, fill="x")

        self.lcd = tk.Frame(screen_border, bg=SCREEN_TEAL)
        self.lcd.pack(fill="both")

        self.img_lbl = tk.Label(self.lcd, bg=SCREEN_TEAL)
        self.img_lbl.pack(pady=10)

        self.name_lbl = tk.Label(self.lcd, text="SYSTEM READY", font=("Verdana", 16, "bold"), bg=SCREEN_TEAL)
        self.name_lbl.pack()

        self.type_lbl = tk.Label(self.lcd, text="", font=("Courier", 12, "bold"), bg=SCREEN_TEAL)
        self.type_lbl.pack()

        self.metrics_lbl = tk.Label(self.lcd, text="HT: -- | WT: --", font=("Consolas", 10), bg=SCREEN_TEAL, fg="#555")
        self.metrics_lbl.pack(pady=5)

        self.desc_lbl = tk.Label(self.lcd, text="Enter name or ID to begin scan.", font=("Arial", 10, "italic"),
                                 bg=SCREEN_TEAL, wraplength=380, pady=15)
        self.desc_lbl.pack()

        # 2. CONTROLS
        ctrl_frame = tk.Frame(self.main_container, bg=POKEDEX_RED)
        ctrl_frame.pack(pady=10)

        self.search_input = tk.Entry(ctrl_frame, font=("Courier", 16), bg=DARK_CONSOLE, 
                                     fg="#00FF00", insertbackground="white", justify="center")
        self.search_input.pack(padx=20, pady=5, fill="x")
        self.search_input.bind("<Return>", lambda e: self.trigger_search())

        btn_box = tk.Frame(ctrl_frame, bg=POKEDEX_RED)
        btn_box.pack()
        tk.Button(btn_box, text="SCAN", command=self.trigger_search, bg="#1976D2", fg="white", width=12, font=("Arial", 10, "bold")).pack(side="left", padx=5)
        tk.Button(btn_box, text="RANDOM", command=self.trigger_random, bg="#388E3C", fg="white", width=12, font=("Arial", 10, "bold")).pack(side="left", padx=5)

        # 3. DATA TABS
        self.tabs = ttk.Notebook(self.main_container)
        self.tabs.pack(fill="both", expand=True, padx=20, pady=10)

        self.stats_tab = tk.Frame(self.tabs, bg=DARK_CONSOLE)
        self.evo_tab = tk.Frame(self.tabs, bg=DARK_CONSOLE)
        self.tabs.add(self.stats_tab, text=" BASE STATS ")
        self.tabs.add(self.evo_tab, text=" EVOLUTIONS ")

    # --- Internal Logic ---

    def trigger_search(self):
        query = self.search_input.get().lower().strip()
        if query: self.fetch_and_update(query)

    def trigger_random(self):
        self.fetch_and_update(str(random.randint(1, 1010)))

    def fetch_and_update(self, identifier):
        try:
            data = PokeAPI.get_pokemon(identifier)
            species = PokeAPI.get_species(data['species']['url'])
            
            self._update_lcd(data, species)
            self._update_stats(data['stats'])
            self._update_evos(species['evolution_chain']['url'])
            
        except Exception as e:
            messagebox.showerror("Error", "Pokémon not found in current database.")

    def _update_lcd(self, data, species):
        # Image fetch
        img_url = data['sprites']['other']['official-artwork']['front_default']
        raw_img = Image.open(BytesIO(requests.get(img_url).content)).resize((180, 180))
        self.current_main_img = ImageTk.PhotoImage(raw_img)
        self.img_lbl.config(image=self.current_main_img)

        # Labels
        self.name_lbl.config(text=f"#{data['id']:03d} {data['name'].upper()}")
        types = [t['type']['name'] for t in data['types']]
        self.type_lbl.config(text=" / ".join([t.upper() for t in types]), fg=TYPE_COLORS.get(types[0], "#333"))
        self.metrics_lbl.config(text=f"HT: {data['height']/10}m  |  WT: {data['weight']/10}kg")

        entry_text = "No log data available."
        for entry in species['flavor_text_entries']:
            if entry['language']['name'] == 'en':
                entry_text = entry['flavor_text'].replace('\n', ' ').replace('\f', ' ')
                break
        self.desc_lbl.config(text=entry_text)

    def _update_stats(self, stats):
        for w in self.stats_tab.winfo_children(): w.destroy()
        for s in stats:
            row = tk.Frame(self.stats_tab, bg=DARK_CONSOLE)
            row.pack(fill="x", padx=20, pady=5)
            tk.Label(row, text=s['stat']['name'].upper()[:10], width=12, bg=DARK_CONSOLE, fg="white", font=("Courier", 8)).pack(side="left")
            pb = ttk.Progressbar(row, length=150)
            pb.pack(side="left", padx=10)
            pb['value'] = (s['base_stat'] / 255) * 100
            tk.Label(row, text=str(s['base_stat']), bg=DARK_CONSOLE, fg="#00FF00", font=("Courier", 8), width=4).pack(side="left")

    def _update_evos(self, url):
        for w in self.evo_tab.winfo_children(): w.destroy()
        self.evo_icons.clear()
        
        # Scrollable area for long evolution chains
        canvas = tk.Canvas(self.evo_tab, bg=DARK_CONSOLE, highlightthickness=0)
        inner_frame = tk.Frame(canvas, bg=DARK_CONSOLE)
        canvas.create_window((210, 0), window=inner_frame, anchor="n")
        canvas.pack(fill="both", expand=True)

        try:
            chain = requests.get(url).json()['chain']
            def walk_chain(node):
                name = node['species']['name']
                p_data = PokeAPI.get_pokemon(name)
                icon_url = p_data['sprites']['front_default']
                icon_img = Image.open(BytesIO(requests.get(icon_url).content)).resize((65, 65))
                photo = ImageTk.PhotoImage(icon_img)
                self.evo_icons.append(photo)
                
                tk.Label(inner_frame, image=photo, text=name.upper(), compound="top",
                         bg=DARK_CONSOLE, fg="white", font=("Arial", 8, "bold")).pack(pady=5)
                
                if node['evolves_to']:
                    tk.Label(inner_frame, text="▼", fg="#00FF00", bg=DARK_CONSOLE).pack()
                    for branch in node['evolves_to']: walk_chain(branch)
            
            walk_chain(chain)
        except:
            tk.Label(inner_frame, text="EVOLUTION DATA UNAVAILABLE", bg=DARK_CONSOLE, fg="white").pack(pady=40)

if __name__ == "__main__":
    root = tk.Tk()
    app = PokedexPro(root)
    root.mainloop()