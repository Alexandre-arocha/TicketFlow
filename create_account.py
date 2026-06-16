from main import UserManager, aplicar_tema, SP


def launch_register(theme_name="claro"):
    import tkinter as tk
    from tkinter import ttk, messagebox

    um = UserManager()
    root = tk.Tk()
    root.title("Criar Conta — TicketFlow")
    root.geometry("420x340")
    p = aplicar_tema(root, theme_name)

    header = ttk.Frame(root, style="Header.TFrame", padding=(SP["lg"], SP["md"]))
    header.pack(fill="x")
    ttk.Label(header, text="🎫 Criar nova conta", style="Title.TLabel").pack(side="left")

    frm = ttk.Frame(root, style="Card.TFrame", padding=SP["lg"])
    frm.pack(fill="both", expand=True)

    ttk.Label(frm, text="Usuário *", style="Muted.TLabel").pack(anchor="w")
    user_entry = ttk.Entry(frm)
    user_entry.pack(fill="x", pady=(SP["xs"], SP["sm"]))

    ttk.Label(frm, text="Senha *", style="Muted.TLabel").pack(anchor="w")
    pass_entry = ttk.Entry(frm, show="•")
    pass_entry.pack(fill="x", pady=(SP["xs"], SP["md"]))

    def criar():
        u = user_entry.get().strip()
        pw = pass_entry.get().strip()
        if not u or not pw:
            messagebox.showerror("Erro", "Usuário e senha são obrigatórios.", parent=root)
            return
        if um.create_user(u, pw, role="user"):
            messagebox.showinfo("Sucesso", "Conta criada com sucesso.", parent=root)
            root.destroy()
        else:
            messagebox.showerror("Erro", "Usuário já existe ou nome inválido.", parent=root)

    ttk.Button(frm, text="Criar conta", style="Success.TButton", command=criar).pack(fill="x")
    root.mainloop()


if __name__ == '__main__':
    launch_register()
