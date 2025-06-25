import tkinter as tk
from tkinter import ttk, messagebox

class Appui:
    def __init__(self, type_appui, position):
        self.type_appui = type_appui
        self.position = position

class Liaison:
    def __init__(self, type_liaison):
        self.type_liaison = type_liaison  # stocke le numéro, ex "1"

class Poutre:
    def __init__(self, longueur, appuis, liaison_gauche, liaison_droite):
        self.longueur = longueur
        self.appuis = appuis
        self.liaison_gauche = liaison_gauche
        self.liaison_droite = liaison_droite

    def get_infos(self):
        txt = f"Poutre de longueur {self.longueur}\nAppuis:\n"
        for appui in self.appuis:
            txt += f" - Type: {appui.type_appui}, Position: {appui.position}\n"
        txt += f"Liaison gauche: {self.liaison_gauche.type_liaison}\n"
        txt += f"Liaison droite: {self.liaison_droite.type_liaison}\n"
        return txt

class PoutreApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Création de Poutres")
        self.geometry("400x650")
        self.poutres = []

        tk.Label(self, text="Longueur de la poutre (m)").pack()
        self.longueur_entry = tk.Entry(self)
        self.longueur_entry.pack()

        tk.Label(self, text="Nombre d'appuis").pack()
        self.nb_appuis_var = tk.IntVar(value=2)
        self.nb_appuis_var.trace_add("write", self.update_appuis)
        self.nb_appuis_entry = tk.Entry(self, textvariable=self.nb_appuis_var)
        self.nb_appuis_entry.pack()

        self.appuis_container = tk.Frame(self)
        self.appuis_container.pack()

        self.appui_frames = []
        self.appui_types = []
        self.appui_positions = []

        self.update_appuis()

        # Liaisons numérotées
        liaison_types = ["1 (rotule)", "2 (encastrement)", "3 (simple)"]
        tk.Label(self, text="Liaison gauche").pack()
        self.liaison_g_var = tk.StringVar(value=liaison_types[0])
        self.liaison_g_menu = ttk.Combobox(self, textvariable=self.liaison_g_var, values=liaison_types)
        self.liaison_g_menu.pack()

        tk.Label(self, text="Liaison droite").pack()
        self.liaison_d_var = tk.StringVar(value=liaison_types[0])
        self.liaison_d_menu = ttk.Combobox(self, textvariable=self.liaison_d_var, values=liaison_types)
        self.liaison_d_menu.pack()

        self.create_button = tk.Button(self, text="Créer une poutre", command=self.creer_poutre)
        self.create_button.pack(pady=10)

        self.result_label = tk.Label(self, text="Aucune poutre créée pour l'instant.", justify=tk.LEFT, anchor="w")
        self.result_label.pack(fill=tk.BOTH, expand=True)

    def update_appuis(self, *args):
        for frame in self.appui_frames:
            frame.destroy()
        self.appui_frames.clear()
        self.appui_types.clear()
        self.appui_positions.clear()
        try:
            nb = int(self.nb_appuis_var.get())
        except:
            nb = 0
        for i in range(nb):
            frame = tk.Frame(self.appuis_container)
            tk.Label(frame, text=f"Appui #{i+1} type").pack(side=tk.LEFT)
            type_var = tk.StringVar()
            type_menu = ttk.Combobox(frame, textvariable=type_var, values=["simple", "double", "encastrement"])
            type_menu.pack(side=tk.LEFT)
            self.appui_types.append(type_var)
            tk.Label(frame, text=" position (m)").pack(side=tk.LEFT)
            pos_var = tk.StringVar()
            tk.Entry(frame, textvariable=pos_var, width=5).pack(side=tk.LEFT)
            self.appui_positions.append(pos_var)
            frame.pack()
            self.appui_frames.append(frame)

    def creer_poutre(self):
        try:
            longueur = float(self.longueur_entry.get())
            nb = int(self.nb_appuis_var.get())
            appuis = []
            for i in range(nb):
                t = self.appui_types[i].get()
                p = float(self.appui_positions[i].get())
                appuis.append(Appui(t, p))
            liaison_gauche_num = self.liaison_g_var.get().split()[0]  # "1", "2", ou "3"
            liaison_droite_num = self.liaison_d_var.get().split()[0]
            liaison_gauche = Liaison(liaison_gauche_num)
            liaison_droite = Liaison(liaison_droite_num)
            poutre = Poutre(longueur, appuis, liaison_gauche, liaison_droite)
            self.poutres.append(poutre)
            self.afficher_historique()
        except Exception as e:
            messagebox.showerror("Erreur", str(e))

    def afficher_historique(self):
        if not self.poutres:
            self.result_label.config(text="Aucune poutre créée pour l'instant.")
        else:
            txt = ""
            for i, p in enumerate(self.poutres, 1):
                txt += f"=== Poutre #{i} ===\n{p.get_infos()}\n"
            self.result_label.config(text=txt)

if __name__ == "__main__":
    app = PoutreApp()
    app.mainloop()
