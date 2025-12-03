"""
RapidChain Wallet GUI
Modern, premium wallet application with advanced features
"""
import customtkinter as ctk
from tkinter import messagebox
import threading
import time
import json
from datetime import datetime
import pyperclip  # You might need to install this: pip install pyperclip
from wallet_client import WalletClient

# --- Theme Configuration ---
THEME = {
    "bg_dark": "#1a1a1a",
    "bg_card": "#2b2b2b", 
    "accent": "#1f538d",
    "accent_hover": "#14375e",
    "text_main": "#ffffff",
    "text_sub": "#aaaaaa",
    "success": "#2cc985",
    "error": "#ff4d4d"
}

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

class ModernWalletGUI(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("RapidChain Wallet")
        self.geometry("1100x700")
        self.configure(fg_color=THEME["bg_dark"])
        
        self.client = WalletClient()
        self.current_tab = None
        self.nav_buttons = {}
        
        # Admin state
        self.admin_wallet = None
        self.admin_unlocked = False
        
        # Load wallet or show welcome
        if self.client.load_wallet():
            self.setup_main_interface()
        else:
            self.show_welcome_screen()

    def copy_to_clipboard(self, text):
        """Copy text to clipboard and show feedback"""
        self.clipboard_clear()
        self.clipboard_append(text)
        self.show_toast("Copied to clipboard!")

    def show_toast(self, message, duration=2000):
        """Show a temporary floating message"""
        toast = ctk.CTkLabel(self, text=message, fg_color=THEME["accent"], 
                            text_color="white", corner_radius=6, padx=15, pady=8)
        toast.place(relx=0.5, rely=0.9, anchor="center")
        self.after(duration, toast.destroy)

    # --- Welcome Screen ---
    def show_welcome_screen(self):
        for widget in self.winfo_children(): widget.destroy()
        
        frame = ctk.CTkFrame(self, fg_color="transparent")
        frame.place(relx=0.5, rely=0.5, anchor="center")
        
        ctk.CTkLabel(frame, text="RapidChain", font=("Roboto", 40, "bold")).pack(pady=(0, 10))
        ctk.CTkLabel(frame, text="Next Gen Blockchain Wallet", font=("Roboto", 16), text_color=THEME["text_sub"]).pack(pady=(0, 40))
        
        ctk.CTkButton(frame, text="Create New Wallet", command=self.create_wallet, 
                     width=250, height=50, font=("Roboto", 15, "bold"), fg_color=THEME["accent"], hover_color=THEME["accent_hover"]).pack(pady=10)
        
        ctk.CTkButton(frame, text="Restore from Mnemonic", command=self.restore_wallet,
                     width=250, height=50, font=("Roboto", 15, "bold"), fg_color="transparent", border_width=2, border_color=THEME["text_sub"]).pack(pady=10)

    def create_wallet(self):
        result = self.client.create_wallet()
        self.show_mnemonic_dialog(result)

    def show_mnemonic_dialog(self, wallet_data):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Backup Your Wallet")
        dialog.geometry("600x450")
        dialog.configure(fg_color=THEME["bg_dark"])
        dialog.grab_set()
        
        ctk.CTkLabel(dialog, text="Secret Recovery Phrase", font=("Roboto", 20, "bold")).pack(pady=20)
        ctk.CTkLabel(dialog, text="Write these words down. Do not share them.", text_color=THEME["error"]).pack()
        
        phrase_box = ctk.CTkTextbox(dialog, font=("Courier", 16), height=120, fg_color=THEME["bg_card"], corner_radius=10)
        phrase_box.pack(padx=30, pady=20, fill="x")
        phrase_box.insert("1.0", wallet_data["mnemonic"])
        phrase_box.configure(state="disabled")
        
        ctk.CTkButton(dialog, text="I Have Saved It", command=lambda: [dialog.destroy(), self.setup_main_interface()],
                     width=200, height=45, fg_color=THEME["accent"]).pack(pady=20)

    def restore_wallet(self):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Restore Wallet")
        dialog.geometry("600x400")
        dialog.configure(fg_color=THEME["bg_dark"])
        
        ctk.CTkLabel(dialog, text="Enter Recovery Phrase", font=("Roboto", 20, "bold")).pack(pady=20)
        
        entry = ctk.CTkTextbox(dialog, height=100, font=("Courier", 14), fg_color=THEME["bg_card"])
        entry.pack(padx=30, pady=10, fill="x")
        
        def do_restore():
            try:
                self.client.restore_wallet(entry.get("1.0", "end").strip())
                dialog.destroy()
                self.setup_main_interface()
            except Exception as e:
                messagebox.showerror("Error", str(e))
                
        ctk.CTkButton(dialog, text="Restore Wallet", command=do_restore, width=200, height=45).pack(pady=20)

    # --- Main Interface ---
    def setup_main_interface(self):
        for widget in self.winfo_children(): widget.destroy()
        
        # Grid Layout: 2 columns (Sidebar, Content)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # Sidebar
        self.sidebar = ctk.CTkFrame(self, width=220, corner_radius=0, fg_color=THEME["bg_card"])
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)
        
        # Logo
        ctk.CTkLabel(self.sidebar, text="⚡ RapidChain", font=("Roboto", 22, "bold")).pack(pady=30, padx=20, anchor="w")
        
        # Navigation
        self.nav_container = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        self.nav_container.pack(fill="x", padx=10)
        
        
        tabs = [
            ("Dashboard", "🏠"),
            ("Send", "💸"),
            ("Transactions", "📜"),
            ("Tokens", "🪙"),
            ("NFTs", "🖼️"),
            ("Contracts", "📝"),
            ("Explorer", "🌍"),
            ("Deploy", "🚀"),
            ("Data", "💾"),
            ("Admin", "👑")
        ]
        
        
        for name, icon in tabs:
            btn = ctk.CTkButton(self.nav_container, text=f"  {icon}  {name}", anchor="w",
                               font=("Roboto", 14), height=45, corner_radius=8,
                               fg_color="transparent", text_color=THEME["text_sub"],
                               hover_color=THEME["bg_dark"],
                               command=lambda n=name: self.switch_tab(n))
            btn.pack(fill="x", pady=2)
            self.nav_buttons[name] = btn
            
        # Status Bar (Bottom of Sidebar)
        status_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        status_frame.pack(side="bottom", fill="x", padx=15, pady=20)
        ctk.CTkLabel(status_frame, text="● Node Online", text_color=THEME["success"], font=("Roboto", 11)).pack(anchor="w")
        self.block_height_label = ctk.CTkLabel(status_frame, text="Block: Syncing...", text_color=THEME["text_sub"], font=("Roboto", 11))
        self.block_height_label.pack(anchor="w")

        # Content Area
        self.content_area = ctk.CTkFrame(self, fg_color="transparent")
        self.content_area.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        
        # Log Panel (Persistent, attached to Main Window)
        self.log_panel = ctk.CTkFrame(self, height=150, fg_color="#1a1a1a", corner_radius=10)
        self.log_panel.pack_propagate(False) # Fixed height
        
        # Log Header
        log_header = ctk.CTkFrame(self.log_panel, height=30, fg_color="#2b2b2b", corner_radius=0)
        log_header.pack(fill="x")
        ctk.CTkLabel(log_header, text="Console", font=("Roboto", 12, "bold"), text_color="gray").pack(side="left", padx=10)
        ctk.CTkButton(log_header, text="✕", width=30, height=20, fg_color="transparent", hover_color="#c42b1c", 
                     command=lambda: self.log_panel.grid_forget()).pack(side="right", padx=5)
        
        # Log Text
        self.log_text = ctk.CTkTextbox(self.log_panel, font=("Courier", 11), fg_color="transparent")
        self.log_text.pack(fill="both", expand=True, padx=5, pady=5)
        self.log_text.configure(state="disabled")

        self.switch_tab("Dashboard")
        self.start_auto_refresh()

    def log_message(self, message, level="info"):
        """Logs a message to the console panel and shows it."""
        # Use grid to show at bottom of content column
        self.log_panel.grid(row=1, column=1, sticky="ew", padx=20, pady=(0, 20))
        
        timestamp = datetime.now().strftime("%H:%M:%S")
        tag = "INFO"
        color = "white"
        
        if level == "error":
            tag = "ERROR"
            color = "#ff4d4f"
        elif level == "success":
            tag = "SUCCESS"
            color = "#52c41a"
            
        formatted_msg = f"[{timestamp}] [{tag}] {message}\n"
        
        self.log_text.configure(state="normal")
        self.log_text.insert("end", formatted_msg)
        self.log_text.see("end")
        self.log_text.configure(state="disabled")
        
        # Highlight error lines (basic)
        # For a full implementation we'd use tags, but simple text is fine for now

    def switch_tab(self, tab_name):
        # Update active state
        for name, btn in self.nav_buttons.items():
            if name == tab_name:
                btn.configure(fg_color=THEME["accent"], text_color="white")
            else:
                btn.configure(fg_color="transparent", text_color=THEME["text_sub"])
        
        # Clear content
        for widget in self.content_area.winfo_children(): widget.destroy()
        
        # Header
        header = ctk.CTkFrame(self.content_area, fg_color="transparent", height=50)
        header.pack(fill="x", pady=(0, 20))
        ctk.CTkLabel(header, text=tab_name, font=("Roboto", 28, "bold")).pack(side="left")
        
        # Render Tab
        method_name = f"render_{tab_name.lower()}"
        if hasattr(self, method_name):
            getattr(self, method_name)()

    # --- Tabs ---
    
    def render_dashboard(self):
        # Balance Card
        card = ctk.CTkFrame(self.content_area, fg_color=THEME["bg_card"], corner_radius=15, height=180)
        card.pack(fill="x", pady=(0, 20))
        card.pack_propagate(False)
        
        ctk.CTkLabel(card, text="Total Balance", font=("Roboto", 14), text_color=THEME["text_sub"]).place(x=30, y=30)
        self.dash_balance_label = ctk.CTkLabel(card, text="--- COIN", font=("Roboto", 42, "bold"))
        self.dash_balance_label.place(x=30, y=60)
        
        # Address with Copy
        addr_frame = ctk.CTkFrame(card, fg_color="#222222", corner_radius=8)
        addr_frame.place(x=30, y=125)
        
        addr = self.client.wallet.address
        ctk.CTkLabel(addr_frame, text=f"{addr[:10]}...{addr[-8:]}", font=("Courier", 13), text_color="#888888").pack(side="left", padx=(10, 5), pady=5)
        ctk.CTkButton(addr_frame, text="📋", width=30, height=25, fg_color="transparent", hover_color="#333333",
                     command=lambda: self.copy_to_clipboard(addr)).pack(side="left", padx=(0, 5))

        # Quick Actions
        actions = ctk.CTkFrame(self.content_area, fg_color="transparent")
        actions.pack(fill="x")
        
        for text, cmd, color in [("Send Coins", "Send", THEME["accent"]), ("Deploy Contract", "Deploy", "#722ed1")]:
            btn = ctk.CTkButton(actions, text=text, font=("Roboto", 15, "bold"), height=50, 
                               fg_color=color, hover_color=color, # slightly darker for hover ideally
                               command=lambda t=cmd: self.switch_tab(t))
            btn.pack(side="left", fill="x", expand=True, padx=5)

    def render_send(self):
        card = ctk.CTkFrame(self.content_area, fg_color=THEME["bg_card"], corner_radius=15)
        card.pack(fill="both", expand=True)
        
        form = ctk.CTkFrame(card, fg_color="transparent")
        form.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.8)
        
        ctk.CTkLabel(form, text="Receiver Address", font=("Roboto", 14, "bold")).pack(anchor="w", pady=(0, 5))
        recv_entry = ctk.CTkEntry(form, placeholder_text="0x...", height=45, font=("Courier", 14))
        recv_entry.pack(fill="x", pady=(0, 20))
        
        ctk.CTkLabel(form, text="Amount (COIN)", font=("Roboto", 14, "bold")).pack(anchor="w", pady=(0, 5))
        amount_entry = ctk.CTkEntry(form, placeholder_text="0.00", height=45, font=("Roboto", 14))
        amount_entry.pack(fill="x", pady=(0, 30))
        
        def send():
            try:
                amt = float(amount_entry.get())
                rcv = recv_entry.get()
                if not rcv: raise ValueError("Address required")
                
                res = self.client.transfer(rcv, amt)
                if res["success"]:
                    self.show_toast("Transaction Sent!")
                    recv_entry.delete(0, "end")
                    amount_entry.delete(0, "end")
                    self.switch_tab("Dashboard")
                else:
                    messagebox.showerror("Error", res["message"])
            except Exception as e:
                messagebox.showerror("Error", str(e))
        
        ctk.CTkButton(form, text="Send Transaction", height=50, font=("Roboto", 16, "bold"), 
                     fg_color=THEME["accent"], command=send).pack(fill="x")

    def render_transactions(self):
        # Header
        header = ctk.CTkFrame(self.content_area, fg_color="transparent")
        header.pack(fill="x", pady=(0, 20))
        ctk.CTkLabel(header, text="Transaction History", font=("Roboto", 24, "bold")).pack(side="left")
        
        ctk.CTkButton(header, text="Refresh", width=100, command=lambda: self.switch_tab("Transactions")).pack(side="right")
        
        scroll = ctk.CTkScrollableFrame(self.content_area, fg_color="transparent")
        scroll.pack(fill="both", expand=True)
        
        def load_history():
            try:
                # Get latest block
                latest = self.client.get_latest_block()
                if not latest:
                    ctk.CTkLabel(scroll, text="Could not fetch chain data.", text_color=THEME["error"]).pack(pady=20)
                    return
                
                start_idx = latest.index
                end_idx = max(0, start_idx - 20) # Scan last 20 blocks
                
                found_count = 0
                my_addr = self.client.wallet.address if self.client.wallet else ""
                
                for i in range(start_idx, end_idx - 1, -1):
                    block = self.client.get_block(i)
                    if not block: continue
                    
                    txs = json.loads(block.transactions_json)
                    for tx in txs:
                        # Check if related to me
                        is_sender = tx['principal_id'] == my_addr
                        # For now we don't easily know receiver unless we parse payload
                        # But let's just show all for now if we can't filter easily, 
                        # OR just show recent network activity if we can't filter?
                        # The user asked for "my transactions".
                        # If I am sender, show it.
                        if is_sender:
                            found_count += 1
                            self.render_tx_card(scroll, tx, block.timestamp, "OUT")
                            
                if found_count == 0:
                     ctk.CTkLabel(scroll, text="No recent transactions found in last 20 blocks.", text_color="gray").pack(pady=50)
                     
            except Exception as e:
                ctk.CTkLabel(scroll, text=f"Error loading history: {e}", text_color=THEME["error"]).pack(pady=20)
                
        threading.Thread(target=load_history, daemon=True).start()

    def render_tx_card(self, parent, tx, timestamp, direction=""):
        card = ctk.CTkFrame(parent, fg_color=THEME["bg_card"], corner_radius=10)
        card.pack(fill="x", pady=5)
        
        # Icon
        icon = "↗️" if direction == "OUT" else "tx"
        ctk.CTkLabel(card, text=icon, font=("Roboto", 20)).pack(side="left", padx=15)
        
        # Info
        info = ctk.CTkFrame(card, fg_color="transparent")
        info.pack(side="left", pady=10)
        
        type_lbl = ctk.CTkLabel(info, text=tx['type'], font=("Roboto", 14, "bold"))
        type_lbl.pack(anchor="w")
        
        ts = datetime.fromtimestamp(timestamp).strftime('%Y-%m-%d %H:%M')
        ctk.CTkLabel(info, text=ts, font=("Courier", 11), text_color="gray").pack(anchor="w")
        
        # Hash (truncated)
        # We need to calculate hash or if it's in the dict
        # The node returns tx list without hash in GetBlock? 
        # Wait, GetBlock returns transactions_json.
        # Let's just show type and payload summary
        
        # Payload
        payload_str = str(tx['payload'])
        if len(payload_str) > 50: payload_str = payload_str[:50] + "..."
        ctk.CTkLabel(card, text=payload_str, text_color="gray").pack(side="right", padx=20)

    def render_explorer(self, view="home", **kwargs):
        # Clear previous content
        for widget in self.content_area.winfo_children(): widget.destroy()
        
        # Main Container (Full Width)
        container = ctk.CTkFrame(self.content_area, fg_color="transparent")
        container.pack(fill="both", expand=True)
        
        # Header (Search & Nav)
        header = ctk.CTkFrame(container, fg_color="transparent", height=60)
        header.pack(fill="x", pady=(0, 20))
        
        # Title / Breadcrumbs
        nav_frame = ctk.CTkFrame(header, fg_color="transparent")
        nav_frame.pack(side="left")
        
        if view == "home":
             ctk.CTkLabel(nav_frame, text="Blockchain Explorer", font=("Roboto", 26, "bold")).pack(side="left")
        else:
             ctk.CTkButton(nav_frame, text="← Home", width=80, fg_color="transparent", border_width=1, 
                          text_color=THEME["text_sub"], hover_color=THEME["bg_card"],
                          command=lambda: self.render_explorer("home")).pack(side="left", padx=(0, 15))
             
             title_map = {"block": "Block Details", "transaction": "Transaction Details", "address": "Address Details"}
             ctk.CTkLabel(nav_frame, text=title_map.get(view, "Details"), font=("Roboto", 22, "bold")).pack(side="left")

        # Search Bar
        search_frame = ctk.CTkFrame(header, fg_color=THEME["bg_card"], corner_radius=20)
        search_frame.pack(side="right", fill="y")
        
        entry = ctk.CTkEntry(search_frame, placeholder_text="Search by Address / Txn Hash / Block...", 
                            width=350, height=40, border_width=0, fg_color="transparent")
        entry.pack(side="left", padx=10)
        
        def do_search():
            query = entry.get().strip()
            if not query: return
            
            # Show loading
            self.show_toast("Searching...")
            
            def check():
                # Detect Type
                if query.startswith("0x") and len(query) == 42:
                    self.after(0, lambda: self.render_explorer("address", address=query))
                elif len(query) == 64 or query.startswith("0x"): # Hash
                    # Try Block
                    blk = self.client.get_block(query)
                    if blk and blk.hash:
                         self.after(0, lambda: self.render_explorer("block", block_hash=query))
                         return
                    
                    # Try Tx
                    tx = self.client.get_transaction(query)
                    if tx and tx.hash:
                         self.after(0, lambda: self.render_explorer("transaction", tx_hash=query))
                         return
                         
                    self.after(0, lambda: self.show_toast("Not found"))
                elif query.isdigit():
                    self.render_explorer("block", block_index=int(query))
                else:
                    self.after(0, lambda: self.show_toast("Invalid search format"))
            
            threading.Thread(target=check, daemon=True).start()
            
        ctk.CTkButton(search_frame, text="🔍", width=50, height=40, fg_color=THEME["accent"], 
                     corner_radius=20, command=do_search).pack(side="right", padx=2)

        # Content Router
        content = ctk.CTkFrame(container, fg_color="transparent")
        content.pack(fill="both", expand=True)
        
        if view == "home":
            self._render_explorer_home(content)
        elif view == "block":
            self._render_block_detail(content, kwargs.get("block_hash"), kwargs.get("block_index"))
        elif view == "transaction":
            self._render_tx_detail(content, kwargs.get("tx_hash"))
        elif view == "address":
            self._render_address_detail(content, kwargs.get("address"))

    def _render_explorer_home(self, parent):
        # Two Columns: Latest Blocks | Latest Transactions
        grid = ctk.CTkFrame(parent, fg_color="transparent")
        grid.pack(fill="both", expand=True)
        grid.grid_columnconfigure(0, weight=1)
        grid.grid_columnconfigure(1, weight=1)
        grid.grid_rowconfigure(0, weight=1)
        
        # Blocks Column
        b_frame = ctk.CTkFrame(grid, fg_color=THEME["bg_card"], corner_radius=15)
        b_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        
        ctk.CTkLabel(b_frame, text="📦 Latest Blocks", font=("Roboto", 18, "bold")).pack(anchor="w", padx=20, pady=20)
        b_scroll = ctk.CTkScrollableFrame(b_frame, fg_color="transparent")
        b_scroll.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
        # Txs Column
        t_frame = ctk.CTkFrame(grid, fg_color=THEME["bg_card"], corner_radius=15)
        t_frame.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        
        ctk.CTkLabel(t_frame, text="📄 Latest Transactions", font=("Roboto", 18, "bold")).pack(anchor="w", padx=20, pady=20)
        t_scroll = ctk.CTkScrollableFrame(t_frame, fg_color="transparent")
        t_scroll.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
        def load_data():
            try:
                latest = self.client.get_latest_block()
                if not latest: return
                
                # Load Blocks
                start = latest.index
                end = max(0, start - 9)
                
                for i in range(start, end - 1, -1):
                    block = self.client.get_block(i)
                    if not block: continue
                    self.after(0, lambda b=block: self.render_block_card(b_scroll, b, simple=True))
                    
                    # Load Txs from this block (limit to recent few for home)
                    txs = json.loads(block.transactions_json)
                    for tx in txs[:5]: # Show max 5 per block on home
                        self.after(0, lambda t=tx, ts=block.timestamp: self.render_tx_card(t_scroll, t, ts, clickable=True, simple=True))
                        
            except Exception as e:
                print(f"Explorer Home Error: {e}")

        threading.Thread(target=load_data, daemon=True).start()

    def _render_block_detail(self, parent, block_hash=None, block_index=None):
        scroll = ctk.CTkScrollableFrame(parent, fg_color="transparent")
        scroll.pack(fill="both", expand=True)
        
        def load():
            try:
                if block_hash:
                    block = self.client.get_block(block_hash)
                else:
                    block = self.client.get_block(block_index)
                
                if not block:
                    self.after(0, lambda: ctk.CTkLabel(scroll, text="Block not found", text_color="red").pack(pady=20))
                    return

                def show(b):
                    # Overview Card
                    card = ctk.CTkFrame(scroll, fg_color=THEME["bg_card"], corner_radius=10)
                    card.pack(fill="x", pady=10)
                    
                    rows = [
                        ("Block Height:", f"#{b.index}"),
                        ("Hash:", b.hash),
                        ("Timestamp:", datetime.fromtimestamp(b.timestamp).strftime('%Y-%m-%d %H:%M:%S')),
                        ("Transactions:", f"{len(json.loads(b.transactions_json))} transactions"),
                        ("Validator:", b.validator),
                        ("Parent Hash:", b.previous_hash),
                    ]
                    
                    for label, val in rows:
                        row = ctk.CTkFrame(card, fg_color="transparent", height=40)
                        row.pack(fill="x", padx=20, pady=5)
                        ctk.CTkLabel(row, text=label, width=150, anchor="w", text_color="gray", font=("Roboto", 14)).pack(side="left")
                        ctk.CTkLabel(row, text=val, font=("Courier", 13)).pack(side="left")

                    # Transactions Table
                    ctk.CTkLabel(scroll, text="Transactions", font=("Roboto", 20, "bold")).pack(anchor="w", pady=(30, 10))
                    
                    txs = json.loads(b.transactions_json)
                    if not txs:
                        ctk.CTkLabel(scroll, text="No transactions in this block", text_color="gray").pack(pady=20)
                    else:
                        for tx in txs:
                            self.render_tx_card(scroll, tx, b.timestamp, clickable=True)

                self.after(0, lambda: show(block))
            except Exception as e:
                self.after(0, lambda: ctk.CTkLabel(scroll, text=f"Error: {e}", text_color="red").pack())
        
        threading.Thread(target=load, daemon=True).start()

    def _render_tx_detail(self, parent, tx_hash):
        scroll = ctk.CTkScrollableFrame(parent, fg_color="transparent")
        scroll.pack(fill="both", expand=True)
        
        def load():
            try:
                tx = self.client.get_transaction(tx_hash)
                if not tx or not tx.hash:
                    self.after(0, lambda: ctk.CTkLabel(scroll, text="Transaction not found", text_color="red").pack(pady=20))
                    return

                def show(t):
                    # Status Badge
                    status_color = THEME["success"] if t.status == "MINED" else "#faad14"
                    
                    card = ctk.CTkFrame(scroll, fg_color=THEME["bg_card"], corner_radius=10)
                    card.pack(fill="x", pady=10)
                    
                    # Top Row: Hash & Status
                    top = ctk.CTkFrame(card, fg_color="transparent")
                    top.pack(fill="x", padx=20, pady=20)
                    ctk.CTkLabel(top, text="Transaction Hash:", text_color="gray", font=("Roboto", 14)).pack(side="left")
                    ctk.CTkLabel(top, text=t.hash, font=("Courier", 14, "bold"), text_color=THEME["text_main"]).pack(side="left", padx=10)
                    ctk.CTkLabel(top, text=t.status, text_color="white", fg_color=status_color, corner_radius=6, width=80, height=24).pack(side="right")

                    # Details
                    rows = [
                        ("Block:", f"#{t.block_index}" if t.block_index >= 0 else "Pending"),
                        ("Timestamp:", datetime.fromtimestamp(t.timestamp).strftime('%Y-%m-%d %H:%M:%S')),
                        ("From:", t.principal_id),
                        ("Type:", t.type),
                    ]
                    
                    for label, val in rows:
                        row = ctk.CTkFrame(card, fg_color="transparent", height=35)
                        row.pack(fill="x", padx=20, pady=4)
                        ctk.CTkLabel(row, text=label, width=150, anchor="w", text_color="gray").pack(side="left")
                        
                        if label == "From:":
                             btn = ctk.CTkButton(row, text=val, fg_color="transparent", text_color=THEME["accent"], 
                                                anchor="w", height=20, font=("Courier", 13),
                                                command=lambda a=val: self.render_explorer("address", address=a))
                             btn.pack(side="left")
                        elif label == "Block:" and t.block_index >= 0:
                             btn = ctk.CTkButton(row, text=val, fg_color="transparent", text_color=THEME["accent"], 
                                                anchor="w", height=20, font=("Roboto", 13),
                                                command=lambda i=t.block_index: self.render_explorer("block", block_index=i))
                             btn.pack(side="left")
                        else:
                             ctk.CTkLabel(row, text=val, font=("Courier", 13)).pack(side="left")

                    # Error Message (if any)
                    if t.error:
                        err_frame = ctk.CTkFrame(card, fg_color="#330000", corner_radius=5, border_width=1, border_color="red")
                        err_frame.pack(fill="x", padx=20, pady=(10, 0))
                        ctk.CTkLabel(err_frame, text=f"Error: {t.error}", text_color="#ffcccc", font=("Roboto", 12)).pack(padx=10, pady=5, anchor="w")

                    # Payload Section
                    ctk.CTkLabel(card, text="Payload / Data", font=("Roboto", 14, "bold")).pack(anchor="w", padx=20, pady=(20, 5))
                    p_frame = ctk.CTkFrame(card, fg_color="#111", corner_radius=5)
                    p_frame.pack(fill="x", padx=20, pady=(0, 20))
                    
                    payload_str = json.dumps(json.loads(t.payload_json) if hasattr(t, 'payload_json') else t.payload, indent=2)
                    ctk.CTkTextbox(p_frame, height=120, fg_color="transparent", font=("Courier", 12), text_color="#ccc").pack(fill="both", padx=10, pady=10)
                    # Note: Can't insert easily here due to threading, but let's try just label for simple view
                    # Actually, let's use a label for now to avoid complexity
                    
                    # Events Section
                    if t.events:
                        ctk.CTkLabel(scroll, text="Events Emitted", font=("Roboto", 20, "bold")).pack(anchor="w", pady=(30, 10))
                        for e in t.events:
                            ecard = ctk.CTkFrame(scroll, fg_color=THEME["bg_card"], corner_radius=10)
                            ecard.pack(fill="x", pady=5)
                            
                            # Event Name
                            h = ctk.CTkFrame(ecard, fg_color="transparent")
                            h.pack(fill="x", padx=15, pady=10)
                            ctk.CTkLabel(h, text=e.event_name, font=("Roboto", 16, "bold"), text_color=THEME["accent"]).pack(side="left")
                            ctk.CTkLabel(h, text=f"Contract: {e.contract_address}", font=("Courier", 12), text_color="gray").pack(side="right")
                            
                            # Args
                            ctk.CTkLabel(ecard, text=f"Args: {e.args_json}", font=("Courier", 12), anchor="w").pack(fill="x", padx=15, pady=(0, 15))

                self.after(0, lambda: show(t))
            except Exception as e:
                self.after(0, lambda: ctk.CTkLabel(scroll, text=f"Error: {e}", text_color="red").pack())
        
        threading.Thread(target=load, daemon=True).start()

    def _render_address_detail(self, parent, address):
        scroll = ctk.CTkScrollableFrame(parent, fg_color="transparent")
        scroll.pack(fill="both", expand=True)
        
        def load():
            try:
                acc = self.client.get_account(address)
                if not acc:
                    self.after(0, lambda: ctk.CTkLabel(scroll, text="Address not found (never active)", text_color="gray").pack(pady=20))
                
                def show(a):
                    # Overview Card
                    card = ctk.CTkFrame(scroll, fg_color=THEME["bg_card"], corner_radius=10)
                    card.pack(fill="x", pady=10)
                    
                    # Header
                    h = ctk.CTkFrame(card, fg_color="transparent")
                    h.pack(fill="x", padx=20, pady=20)
                    # Avatar placeholder
                    ctk.CTkLabel(h, text="👤", font=("Roboto", 32)).pack(side="left", padx=(0, 15))
                    
                    info = ctk.CTkFrame(h, fg_color="transparent")
                    info.pack(side="left")
                    ctk.CTkLabel(info, text="Address", text_color="gray", font=("Roboto", 12)).pack(anchor="w")
                    ctk.CTkLabel(info, text=address, font=("Courier", 20, "bold")).pack(anchor="w")
                    
                    # Balance
                    bal = a.balance if a else 0
                    ctk.CTkLabel(card, text=f"{bal:,.4f} COIN", font=("Roboto", 32, "bold"), text_color=THEME["success"]).pack(anchor="w", padx=20, pady=(0, 10))
                    
                    # Details
                    rows = [
                        ("Nonce:", str(a.nonce if a else 0)),
                        ("Type:", "Contract" if a and a.data and "code" in a.data else "Wallet"),
                    ]
                    for label, val in rows:
                        row = ctk.CTkFrame(card, fg_color="transparent", height=30)
                        row.pack(fill="x", padx=20, pady=2)
                        ctk.CTkLabel(row, text=label, width=100, anchor="w", text_color="gray").pack(side="left")
                        ctk.CTkLabel(row, text=val).pack(side="left")

                    # Contract Code
                    if a and a.data:
                        try:
                            data_json = json.loads(a.data)
                            if data_json.get("code"):
                                ctk.CTkLabel(scroll, text="Contract Bytecode", font=("Roboto", 18, "bold")).pack(anchor="w", pady=(30, 10))
                                code_frame = ctk.CTkFrame(scroll, fg_color="#111", corner_radius=5)
                                code_frame.pack(fill="x")
                                # Just show preview
                                code_prev = data_json["code"][:200] + "..." if len(data_json["code"]) > 200 else data_json["code"]
                                ctk.CTkLabel(code_frame, text=code_prev, font=("Courier", 11), text_color="#ccc", justify="left").pack(padx=15, pady=15, anchor="w")

                            if data_json.get("storage"):
                                ctk.CTkLabel(scroll, text="Contract Storage", font=("Roboto", 18, "bold")).pack(anchor="w", pady=(30, 10))
                                store_frame = ctk.CTkFrame(scroll, fg_color="#111", corner_radius=5)
                                store_frame.pack(fill="x")
                                
                                store_str = json.dumps(data_json["storage"], indent=2)
                                ctk.CTkLabel(store_frame, text=store_str, font=("Courier", 11), text_color="#ccc", justify="left").pack(padx=15, pady=15, anchor="w")
                        except: pass

                self.after(0, lambda: show(acc))
            except Exception as e:
                self.after(0, lambda: ctk.CTkLabel(scroll, text=f"Error: {e}", text_color="red").pack())
        
        threading.Thread(target=load, daemon=True).start()

    def render_tx_card(self, parent, tx, timestamp, direction="", clickable=False, simple=False):
        card = ctk.CTkFrame(parent, fg_color=THEME["bg_card"], corner_radius=10)
        card.pack(fill="x", pady=5)
        
        # Simple Mode (for lists)
        if simple:
            # Icon
            icon = "📄"
            ctk.CTkLabel(card, text=icon, font=("Roboto", 16)).pack(side="left", padx=10)
            
            # Hash & Time
            mid = ctk.CTkFrame(card, fg_color="transparent")
            mid.pack(side="left", fill="x", expand=True)
            
            # Hash Button
            tx_hash = tx.get('hash', '???')
            if 'hash' not in tx:
                # Try to compute or just show partial
                pass
                
            btn = ctk.CTkButton(mid, text=tx.get('hash', 'Unknown Hash')[:16] + "...", 
                               font=("Courier", 12), fg_color="transparent", text_color=THEME["accent"],
                               anchor="w", width=150,
                               command=lambda: self.render_explorer("transaction", tx_hash=tx.get('hash')))
            btn.pack(anchor="w")
            
            ts = datetime.fromtimestamp(timestamp).strftime('%H:%M')
            ctk.CTkLabel(mid, text=f"{ts} | {tx['type']}", font=("Roboto", 10), text_color="gray").pack(anchor="w")
            
            return

        # Full Card (History)
        # Icon
        icon = "↗️" if direction == "OUT" else "tx"
        ctk.CTkLabel(card, text=icon, font=("Roboto", 20)).pack(side="left", padx=15)
        
        # Info
        info = ctk.CTkFrame(card, fg_color="transparent")
        info.pack(side="left", pady=10)
        
        type_lbl = ctk.CTkLabel(info, text=tx['type'], font=("Roboto", 14, "bold"))
        type_lbl.pack(anchor="w")
        
        ts = datetime.fromtimestamp(timestamp).strftime('%Y-%m-%d %H:%M')
        ctk.CTkLabel(info, text=ts, font=("Courier", 11), text_color="gray").pack(anchor="w")
        
        # Payload
        payload_str = str(tx['payload'])
        if len(payload_str) > 50: payload_str = payload_str[:50] + "..."
        ctk.CTkLabel(card, text=payload_str, text_color="gray").pack(side="right", padx=20)
        
        if clickable and 'hash' in tx:
             ctk.CTkButton(card, text="View", width=60, fg_color=THEME["bg_dark"], 
                          command=lambda: self.render_explorer("transaction", tx_hash=tx['hash'])).pack(side="right", padx=10)

    def render_block_card(self, parent, block, simple=False):
        card = ctk.CTkFrame(parent, fg_color=THEME["bg_card"], corner_radius=10)
        card.pack(fill="x", pady=5)
        
        if simple:
            # Left: Index
            ctk.CTkButton(card, text=f"#{block.index}", font=("Roboto", 14, "bold"), width=50,
                               fg_color="transparent", text_color=THEME["text_main"],
                               command=lambda: self.render_explorer("block", block_index=block.index)).pack(side="left", padx=5)
            
            # Middle: Hash & Time
            mid = ctk.CTkFrame(card, fg_color="transparent")
            mid.pack(side="left", fill="x", expand=True)
            
            h = block.hash[:8] + "..."
            ctk.CTkButton(mid, text=h, font=("Courier", 12), text_color=THEME["accent"], fg_color="transparent",
                         command=lambda: self.render_explorer("block", block_hash=block.hash)).pack(anchor="w")
            
            ts = datetime.fromtimestamp(block.timestamp).strftime('%H:%M:%S')
            ctk.CTkLabel(mid, text=f"{ts} | {len(json.loads(block.transactions_json))} Txs", font=("Roboto", 10), text_color="gray").pack(anchor="w")
            return

        # Full Card
        # Left: Index
        btn = ctk.CTkButton(card, text=f"#{block.index}", font=("Roboto", 16, "bold"), width=60,
                           fg_color="transparent", text_color=THEME["text_main"],
                           command=lambda: self.render_explorer("block", block_index=block.index))
        btn.pack(side="left", padx=5)
        
        # Middle: Hash & Time
        mid = ctk.CTkFrame(card, fg_color="transparent")
        mid.pack(side="left", fill="x", expand=True)
        
        h = block.hash[:10] + "..." + block.hash[-10:]
        ctk.CTkButton(mid, text=h, font=("Courier", 13), text_color=THEME["accent"], fg_color="transparent",
                     command=lambda: self.render_explorer("block", block_hash=block.hash)).pack(anchor="w")
        
        ts = datetime.fromtimestamp(block.timestamp).strftime('%H:%M:%S')
        ctk.CTkLabel(mid, text=f"Time: {ts} | Validator: {block.validator[:8]}...", font=("Roboto", 11), text_color="gray").pack(anchor="w")
        
        # Right: Txs
        tx_count = len(json.loads(block.transactions_json))
        ctk.CTkLabel(card, text=f"{tx_count} Txs", font=("Roboto", 12, "bold"), 
                    fg_color=THEME["bg_dark"], corner_radius=5, width=60).pack(side="right", padx=10)

    def render_deploy(self):
        # Split view: Editor | Options
        container = ctk.CTkFrame(self.content_area, fg_color="transparent")
        container.pack(fill="both", expand=True)
        
        # Editor
        editor_frame = ctk.CTkFrame(container, fg_color=THEME["bg_card"], corner_radius=15)
        editor_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        # Editor Header
        ed_header = ctk.CTkFrame(editor_frame, fg_color="transparent")
        ed_header.pack(fill="x", padx=20, pady=15)
        
        ctk.CTkLabel(ed_header, text="Contract Code", font=("Roboto", 14, "bold")).pack(side="left")
        
        def load_file():
            from tkinter import filedialog
            filename = filedialog.askopenfilename(filetypes=[("Solidity Files", "*.sol"), ("Text Files", "*.txt"), ("All Files", "*.*")])
            if filename:
                try:
                    with open(filename, "r") as f:
                        code_box.delete("1.0", "end")
                        code_box.insert("1.0", f.read())
                        # Trigger parameter detection
                        update_constructor_params()
                except Exception as e:
                    messagebox.showerror("Error", f"Failed to load file: {e}")

        ctk.CTkButton(ed_header, text="📂 Load File", width=100, height=30, 
                     fg_color=THEME["accent"], command=load_file).pack(side="right")
        
        code_box = ctk.CTkTextbox(editor_frame, font=("Courier", 12), fg_color="#1e1e1e")
        code_box.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        code_box.insert("1.0", "// Paste Solidity-like code here\ncontract MyContract {\n    // ...\n}")
        
        # Options Sidebar (Right)
        opts_frame = ctk.CTkFrame(container, width=380, fg_color=THEME["bg_card"], corner_radius=15)
        opts_frame.pack(side="right", fill="y")
        opts_frame.pack_propagate(False)
        
        # Scrollable content for options
        opts_scroll = ctk.CTkScrollableFrame(opts_frame, fg_color="transparent")
        opts_scroll.pack(fill="both", expand=True, padx=10, pady=10)
        
        ctk.CTkLabel(opts_scroll, text="Deployment Options", font=("Roboto", 16, "bold")).pack(pady=(10, 20))
        
        # Contract Name (REQUIRED)
        ctk.CTkLabel(opts_scroll, text="Contract Name (Alias) *", font=("Roboto", 12, "bold"), 
                    text_color=THEME["accent"]).pack(anchor="w", padx=10, pady=(0, 5))
        name_entry = ctk.CTkEntry(opts_scroll, placeholder_text="Required - e.g. MyToken")
        name_entry.pack(fill="x", padx=10, pady=(0, 15))

        # Constructor Parameters Container
        constructor_frame = ctk.CTkFrame(opts_scroll, fg_color="transparent")
        constructor_frame.pack(fill="x", padx=10, pady=(0, 15))
        
        # Storage for parameter entries
        param_entries = {}
        
        def parse_constructor_params(code):
            """Parse constructor parameters from contract code"""
            try:
                import re
                # Find constructor declaration
                pattern = r'constructor\s*\((.*?)\)'
                match = re.search(pattern, code, re.DOTALL)
                if not match:
                    return []
                
                params_str = match.group(1).strip()
                if not params_str:
                    return []
                
                # Parse individual parameters
                params = []
                for param in params_str.split(','):
                    param = param.strip()
                    if param:
                        # Format: "Type name" or "Type name = default"
                        parts = param.split()
                        if len(parts) >= 2:
                            param_type = parts[0]
                            param_name = parts[1]
                            # Check for default value
                            has_default = '=' in param
                            params.append({
                                'type': param_type,
                                'name': param_name,
                                'required': not has_default
                            })
                return params
            except Exception as e:
                print(f"Error parsing constructor: {e}")
                return []
        
        def update_constructor_params():
            """Update constructor parameter inputs based on current code"""
            # Clear existing params
            for widget in constructor_frame.winfo_children():
                widget.destroy()
            param_entries.clear()
            
            code = code_box.get("1.0", "end").strip()
            params = parse_constructor_params(code)
            
            if params:
                ctk.CTkLabel(constructor_frame, text="Constructor Parameters", 
                           font=("Roboto", 13, "bold")).pack(anchor="w", pady=(5, 10))
                
                for param in params:
                    # Parameter label
                    label_text = f"{param['name']} ({param['type']})"
                    if param['required']:
                        label_text += " *"
                    
                    label = ctk.CTkLabel(constructor_frame, text=label_text, 
                                       font=("Roboto", 11))
                    label.pack(anchor="w", pady=(0, 3))
                    
                    # Parameter input
                    placeholder = f"Enter {param['name']}"
                    if not param['required']:
                        placeholder += " (optional)"
                    
                    entry = ctk.CTkEntry(constructor_frame, placeholder_text=placeholder)
                    entry.pack(fill="x", pady=(0, 10))
                    param_entries[param['name']] = {
                        'entry': entry,
                        'type': param['type'],
                        'required': param['required']
                    }
        
        # Detect Parameters Button
        ctk.CTkButton(opts_scroll, text="🔍 Detect Constructor Params", width=200, height=35,
                     fg_color=THEME["bg_dark"], border_width=1, border_color=THEME["accent"],
                     command=update_constructor_params).pack(pady=(0, 15))

        # Deploy As
        deploy_as = ctk.StringVar(value="wallet")
        
        # App Options Container
        app_opts = ctk.CTkFrame(opts_scroll, fg_color="transparent")
        
        def toggle_app_opts():
            if deploy_as.get() == "app":
                app_opts.pack(fill="x", pady=5)
            else:
                app_opts.pack_forget()

        ctk.CTkLabel(opts_scroll, text="Deploy As:", font=("Roboto", 12)).pack(anchor="w", pady=(10, 5))
        ctk.CTkRadioButton(opts_scroll, text="My Wallet", variable=deploy_as, value="wallet", command=toggle_app_opts).pack(anchor="w", pady=5)
        ctk.CTkRadioButton(opts_scroll, text="Application", variable=deploy_as, value="app", command=toggle_app_opts).pack(anchor="w", pady=5)
        
        # App Specific Options
        ctk.CTkLabel(app_opts, text="App ID:", font=("Roboto", 12)).pack(anchor="w", padx=10, pady=(10, 2))
        app_id_entry = ctk.CTkEntry(app_opts, placeholder_text="e.g. game:chess")
        app_id_entry.pack(fill="x", padx=10, pady=5)
        
        ctk.CTkLabel(app_opts, text="App Key Source:", font=("Roboto", 12)).pack(anchor="w", padx=10, pady=(10, 2))
        key_source = ctk.StringVar(value="input")
        
        key_input_frame = ctk.CTkFrame(app_opts, fg_color="transparent")
        key_file_frame = ctk.CTkFrame(app_opts, fg_color="transparent")
        
        def toggle_key_source():
            if key_source.get() == "input":
                key_input_frame.pack(fill="x", padx=5)
                key_file_frame.pack_forget()
            else:
                key_input_frame.pack_forget()
                key_file_frame.pack(fill="x", padx=5)

        ctk.CTkRadioButton(app_opts, text="Input Key (Mnemonic)", variable=key_source, value="input", command=toggle_key_source).pack(anchor="w", padx=10, pady=2)
        ctk.CTkRadioButton(app_opts, text="Load Key File", variable=key_source, value="file", command=toggle_key_source).pack(anchor="w", padx=10, pady=2)
        
        # Input Frame
        key_input_entry = ctk.CTkEntry(key_input_frame, placeholder_text="Enter Mnemonic/Key", show="*")
        key_input_entry.pack(fill="x", pady=5)
        
        # File Frame
        file_path_var = ctk.StringVar()
        def browse_key():
            from tkinter import filedialog
            f = filedialog.askopenfilename()
            if f: 
                file_path_var.set(f)
                # Try to read it
                try:
                    with open(f, "r") as kf:
                        key_input_entry.delete(0, "end")
                        key_input_entry.insert(0, kf.read().strip())
                except: pass

        ctk.CTkButton(key_file_frame, text="Browse...", command=browse_key, width=80, height=25).pack(side="right")
        ctk.CTkLabel(key_file_frame, textvariable=file_path_var, font=("Courier", 10), text_color="gray").pack(side="left", fill="x", expand=True)

        toggle_key_source() # Init state

        def deploy():
            code = code_box.get("1.0", "end").strip()
            if not code: return self.log_message("No code provided", "error")
            
            # Validate contract name (REQUIRED)
            contract_name = name_entry.get().strip()
            if not contract_name:
                return self.log_message("Contract Name is required", "error")
            
            # Build args from parameter entries
            args = []
            code_params = parse_constructor_params(code)
            
            for param in code_params:
                param_name = param['name']
                entry_data = param_entries.get(param_name)
                if entry_data:
                    value = entry_data['entry'].get().strip()
                    
                    # Validate required fields
                    if param['required'] and not value:
                        return self.log_message(f"Parameter '{param_name}' is required", "error")
                    
                    if value:
                        # Convert value based on type
                        param_type = param['type']
                        try:
                            if param_type == "Integer":
                                args.append(int(value))
                            elif param_type == "String":
                                args.append(value)
                            elif param_type == "Boolean":
                                args.append(value.lower() in ['true', '1', 'yes'])
                            else:
                                # Default: treat as string
                                args.append(value)
                        except ValueError:
                            return self.log_message(f"Invalid value for {param_name} ({param_type})", "error")
            
            as_app_val = None
            priv_key = None
            
            if deploy_as.get() == "app":
                as_app_val = app_id_entry.get().strip()
                if not as_app_val: return self.log_message("App ID required", "error")
                
                # Get key from the entry (which is populated by file browse too)
                priv_key = key_input_entry.get().strip()
                if not priv_key: return self.log_message("App Key required", "error")

            # Prepare Transaction Object for Confirmation
            class MockTx:
                def __init__(self, type, principal, payload):
                    self.type = type
                    self.principal_id = principal
                    self.payload = payload
            
            principal = self.client.wallet.address
            if as_app_val:
                principal = f"App: {as_app_val}"
            
            mock_tx = MockTx("DEPLOY", principal, {"code": "...", "args": args})
            
            def on_confirm():
                def run():
                    try:
                        res = self.client.deploy_contract(code, as_app=as_app_val, app_private_key=priv_key, args=args)
                        if res["success"]:
                            addr = res.get("contract_address")
                            msg = f"Deployed! Address: {addr} (Tx: {res['tx_hash'][:10]}...)"
                            
                            # Auto-save with the required name
                            self.client.save_deployed_contract(contract_name, addr)
                            msg += " [Saved to History]"
                                
                            self.after(0, lambda m=msg: self.log_message(m, "success"))
                        else:
                            err_msg = res["message"]
                            self.after(0, lambda m=err_msg: self.log_message(m, "error"))
                    except Exception as e:
                        err_msg = str(e)
                        self.after(0, lambda m=err_msg: self.log_message(m, "error"))
                
                threading.Thread(target=run, daemon=True).start()

            self.show_transaction_dialog(mock_tx, on_confirm)

        # Deploy Button at the bottom of the scrollable area
        ctk.CTkButton(opts_scroll, text="Deploy Now", height=45, fg_color=THEME["accent"], command=deploy).pack(fill="x", pady=20)


    def show_transaction_dialog(self, tx, on_confirm):
        """Show a confirmation dialog for a transaction"""
        dialog = ctk.CTkToplevel(self)
        dialog.title("Sign Transaction")
        dialog.geometry("400x400")
        dialog.transient(self)
        dialog.grab_set()
        
        # Center the dialog
        dialog.update_idletasks()
        x = self.winfo_x() + (self.winfo_width() // 2) - (dialog.winfo_width() // 2)
        y = self.winfo_y() + (self.winfo_height() // 2) - (dialog.winfo_height() // 2)
        dialog.geometry(f"+{x}+{y}")
        
        ctk.CTkLabel(dialog, text="Confirm Transaction", font=("Roboto", 18, "bold")).pack(pady=(20, 10))
        
        # Details Frame
        details = ctk.CTkFrame(dialog, fg_color=THEME["bg_card"], corner_radius=10)
        details.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Helper to add rows
        def add_row(label, value):
            row = ctk.CTkFrame(details, fg_color="transparent")
            row.pack(fill="x", pady=5, padx=10)
            ctk.CTkLabel(row, text=label, font=("Roboto", 12, "bold"), text_color="gray").pack(side="left")
            ctk.CTkLabel(row, text=str(value), font=("Courier", 12)).pack(side="right")

        add_row("Type", tx.type)
        add_row("Sender", f"{tx.principal_id[:10]}...")
        
        if tx.type == "CALL":
            payload = tx.payload
            add_row("Contract", f"{payload.get('contract', '')[:10]}...")
            add_row("Method", payload.get('method', ''))
            
            # Args
            args_frame = ctk.CTkFrame(details, fg_color="#2b2b2b")
            args_frame.pack(fill="x", pady=10, padx=10)
            ctk.CTkLabel(args_frame, text="Arguments:", font=("Roboto", 11, "bold")).pack(anchor="w", padx=5, pady=2)
            args_txt = ctk.CTkTextbox(args_frame, height=60, font=("Courier", 11))
            args_txt.pack(fill="x", padx=5, pady=5)
            args_txt.insert("1.0", str(payload.get('args', [])))
            args_txt.configure(state="disabled")

        def confirm():
            dialog.destroy()
            on_confirm()
            
        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(fill="x", pady=20, padx=20)
        
        ctk.CTkButton(btn_frame, text="Cancel", fg_color="transparent", border_width=1, 
                     border_color="gray", command=dialog.destroy).pack(side="left", expand=True, padx=5)
        
        ctk.CTkButton(btn_frame, text="Sign & Send", fg_color=THEME["accent"], 
                     command=confirm).pack(side="right", expand=True, padx=5)

    def render_contracts(self):
        # Header
        header = ctk.CTkFrame(self.content_area, fg_color="transparent", height=50)
        
        # Address Bar
        bar = ctk.CTkFrame(self.content_area, fg_color=THEME["bg_card"], height=80, corner_radius=10)
        bar.pack(fill="x", pady=(0, 20))
        
        ctk.CTkLabel(bar, text="Contract Address", font=("Roboto", 12, "bold")).place(x=20, y=15)
        entry = ctk.CTkEntry(bar, placeholder_text="0x...", width=450, height=40, font=("Courier", 13))
        entry.place(x=20, y=35)
        
        # Saved Contracts Dropdown
        saved_contracts = self.client.get_deployed_contracts()
        if saved_contracts:
            def on_select(choice):
                # Format: "Alias (0x...)"
                addr = choice.split("(")[-1].strip(")")
                entry.delete(0, "end")
                entry.insert(0, addr)
            
            values = [f"{c['alias']} ({c['address']})" for c in saved_contracts]
            combo = ctk.CTkComboBox(bar, values=values, command=on_select, width=200, height=40)
            combo.set("Select Saved Contract")
            combo.place(x=490, y=35)
            
            btn = ctk.CTkButton(bar, text="Load Interface", width=150, height=40, 
                               fg_color=THEME["accent"], command=lambda: load_contract())
            btn.place(x=710, y=35)
        else:
            btn = ctk.CTkButton(bar, text="Load Interface", width=150, height=40, 
                               fg_color=THEME["accent"], command=lambda: load_contract())
            btn.place(x=490, y=35)
        
        # Main Content Split
        container = ctk.CTkFrame(self.content_area, fg_color="transparent")
        container.pack(fill="both", expand=True)
        
        # Left: Function List
        left = ctk.CTkFrame(container, width=250, fg_color=THEME["bg_card"], corner_radius=10)
        left.pack(side="left", fill="y", padx=(0, 10))
        left.pack_propagate(False)
        
        ctk.CTkLabel(left, text="Functions", font=("Roboto", 14, "bold")).pack(pady=10)
        scroll_list = ctk.CTkScrollableFrame(left, fg_color="transparent")
        scroll_list.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Right: Details/Interaction
        right = ctk.CTkFrame(container, fg_color=THEME["bg_card"], corner_radius=10)
        right.pack(side="right", fill="both", expand=True)
        
        details_content = ctk.CTkFrame(right, fg_color="transparent")
        details_content.pack(fill="both", expand=True, padx=20, pady=20)
        
        ctk.CTkLabel(details_content, text="Load a contract to interact", text_color="gray").place(relx=0.5, rely=0.5, anchor="center")

        def show_func(f):
            for w in details_content.winfo_children(): w.destroy()
            
            ctk.CTkLabel(details_content, text=f["name"], font=("Roboto", 20, "bold")).pack(anchor="w", pady=(0, 20))
            
            entries = {}
            for p in f["params"]:
                # Use rsplit to handle types with spaces (e.g. Map<K, V>)
                parts = p.rsplit(" ", 1)
                if len(parts) == 2:
                    ptype, pname = parts
                else:
                    # Fallback
                    ptype, pname = p.split(" ")[0], p.split(" ")[1]

                ctk.CTkLabel(details_content, text=f"{pname} ({ptype})", font=("Roboto", 12)).pack(anchor="w", pady=(5, 0))
                
                if ptype.lower() == "address":
                    # Frame for entry + button
                    frm = ctk.CTkFrame(details_content, fg_color="transparent")
                    frm.pack(anchor="w", pady=(0, 10), fill="x")
                    
                    e = ctk.CTkEntry(frm, width=300)
                    e.pack(side="left", padx=(0, 10))
                    
                    def fill_addr(entry=e):
                        if self.client.wallet:
                            entry.delete(0, "end")
                            entry.insert(0, self.client.wallet.address)
                            
                    ctk.CTkButton(frm, text="My Address", width=80, height=28, 
                                 fg_color=THEME["accent"], font=("Roboto", 10),
                                 command=fill_addr).pack(side="left")
                else:
                    e = ctk.CTkEntry(details_content, width=400)
                    e.pack(anchor="w", pady=(0, 10))
                    
                entries[pname] = e
                
            res_label = ctk.CTkLabel(details_content, text="", font=("Courier", 14), text_color=THEME["accent"])
            res_label.pack(pady=20, anchor="w")
            
            def call():
                args = [entries[p.split(" ")[1]].get() for p in f["params"]]
                
                def run():
                    try:
                        if f["view"]:
                            # View Call
                            res = self.client.call_contract(self.current_contract, f["name"], args)
                            self.after(0, lambda: res_label.configure(text=f"Result: {res}"))
                            self.after(0, lambda: self.log_message(f"Call {f['name']}: {res}", "success"))
                        else:
                            # Transaction - Prepare First
                            tx = self.client.prepare_contract_tx(self.current_contract, f["name"], args)
                            
                            # Show Dialog on Main Thread
                            def on_sign():
                                def submit():
                                    try:
                                        res = self.client.submit_transaction(tx)
                                        if res["success"]:
                                            self.after(0, lambda: res_label.configure(text=f"Tx Sent: {res['tx_hash'][:10]}..."))
                                            self.after(0, lambda: self.log_message(f"Exec {f['name']}: {res['tx_hash']}", "success"))
                                        else:
                                            self.after(0, lambda: res_label.configure(text=f"Error: {res['message']}"))
                                            self.after(0, lambda m=res["message"]: self.log_message(m, "error"))
                                    except Exception as e:
                                        self.after(0, lambda m=str(e): self.log_message(m, "error"))
                                
                                threading.Thread(target=submit, daemon=True).start()

                            self.after(0, lambda: self.show_transaction_dialog(tx, on_sign))
                            
                    except Exception as e:
                        self.after(0, lambda: res_label.configure(text=f"Error: {e}"))
                        self.after(0, lambda m=str(e): self.log_message(m, "error"))
                
                threading.Thread(target=run, daemon=True).start()
                
            btn_text = "Read" if f["view"] else "Execute"
            btn_col = THEME["success"] if f["view"] else THEME["accent"]
            ctk.CTkButton(details_content, text=btn_text, command=call, fg_color=btn_col, width=150, height=40).pack(pady=10, anchor="w")

        def load_contract():
            addr = entry.get().strip()
            if not addr: return self.log_message("Enter address", "error")
            
            # Clear list
            for w in scroll_list.winfo_children(): w.destroy()
            
            # Clear details
            for w in details_content.winfo_children(): w.destroy()
            ctk.CTkLabel(details_content, text="Select a function...", text_color="gray").place(relx=0.5, rely=0.5, anchor="center")

            def fetch():
                try:
                    # Fetch ABI dynamically from chain bytecode
                    funcs = self.client.get_contract_abi(addr)
                    
                    if funcs is None:
                        self.after(0, lambda: self.log_message("Contract not found on chain.", "error"))
                        return

                    if not funcs:
                        self.after(0, lambda: self.log_message("No functions found or not a valid contract.", "warning"))
                        return
                    
                    self.current_contract = addr
                    
                    def update_ui():
                        seen_funcs = set()
                        for f in funcs:
                            name = f["name"]
                            
                            # Filter out constructors
                            if "constructor" in name.lower():
                                continue
                                
                            # Filter out namespaced functions (containing double underscore)
                            # We assume the global alias (clean name) is always present
                            if "__" in name:
                                continue
                                
                            # Deduplicate
                            if name in seen_funcs:
                                continue
                            seen_funcs.add(name)
                            
                            # Card for function
                            card = ctk.CTkFrame(scroll_list, fg_color=THEME["bg_card"], corner_radius=6)
                            card.pack(fill="x", pady=3, padx=2)
                            
                            # Badge (View vs Exec)
                            is_view = f.get("view", False)
                            badge_col = "#237804" if is_view else "#0050b3" # Darker Green / Blue
                            badge_txt = "READ" if is_view else "EXEC"
                            
                            badge = ctk.CTkLabel(card, text=badge_txt, font=("Roboto", 10, "bold"), 
                                               fg_color=badge_col, text_color="white", corner_radius=4, width=40)
                            badge.pack(side="left", padx=5, pady=5)
                            
                            # Function Name
                            name_lbl = ctk.CTkLabel(card, text=f["name"], font=("Roboto", 13))
                            name_lbl.pack(side="left", padx=5)
                            
                            # Click handler (whole card)
                            def on_click(func=f):
                                show_func(func)
                                
                            # Bind click to all elements
                            for w in [card, badge, name_lbl]:
                                w.bind("<Button-1>", lambda e, func=f: on_click(func))
                                w.configure(cursor="hand2")
                                
                        self.log_message(f"Loaded {len(funcs)} functions for {addr}", "success")

                    self.after(0, update_ui)
                        
                except Exception as e:
                    err = str(e)
                    self.after(0, lambda m=err: self.log_message(f"Failed to load contract: {m}", "error"))
            
            threading.Thread(target=fetch, daemon=True).start()
    def render_tokens(self):
        # Header Actions
        header = ctk.CTkFrame(self.content_area, fg_color="transparent", height=60)
        header.pack(fill="x", pady=(0, 20))
        
        ctk.CTkButton(header, text="+ Add Token", width=150, height=40, fg_color=THEME["accent"], 
                     command=self.add_token_dialog).pack(side="left")
        
        ctk.CTkButton(header, text="Refresh List", width=120, height=40, fg_color="transparent", 
                     border_width=1, border_color=THEME["text_sub"], command=lambda: self.switch_tab("Tokens")).pack(side="left", padx=10)

        # Token List
        scroll = ctk.CTkScrollableFrame(self.content_area, fg_color="transparent")
        scroll.pack(fill="both", expand=True)
        
        def load_tokens():
            try:
                tokens = self.client.get_known_contracts().get("tokens", [])
                if not tokens:
                    ctk.CTkLabel(scroll, text="No tokens found. Add one to get started.", 
                                font=("Roboto", 16), text_color="gray").pack(pady=50)
                    return

                for t in tokens:
                    card = ctk.CTkFrame(scroll, fg_color=THEME["bg_card"], corner_radius=10, height=100)
                    card.pack(fill="x", pady=5)
                    
                    # Info
                    info = ctk.CTkFrame(card, fg_color="transparent")
                    info.pack(side="left", padx=20, pady=15)
                    ctk.CTkLabel(info, text=t["name"], font=("Roboto", 18, "bold")).pack(anchor="w")
                    ctk.CTkLabel(info, text=t["address"], font=("Courier", 11), text_color="gray").pack(anchor="w")
                    
                    # Balance
                    bal_frame = ctk.CTkFrame(card, fg_color="transparent")
                    bal_frame.pack(side="right", padx=20)
                    
                    bal = self.client.get_token_balance(t["address"])
                    ctk.CTkLabel(bal_frame, text=f"{bal}", font=("Roboto", 20, "bold")).pack(anchor="e")
                    
                    # Transfer Btn
                    ctk.CTkButton(bal_frame, text="Transfer", width=100, height=30, fg_color=THEME["accent"],
                                 command=lambda token=t: self.transfer_token_dialog(token)).pack(pady=5)
            except Exception as e:
                ctk.CTkLabel(scroll, text=f"Error loading tokens: {e}", text_color=THEME["error"]).pack(pady=20)
        
        threading.Thread(target=load_tokens, daemon=True).start()

    def add_token_dialog(self):
        d = ctk.CTkToplevel(self)
        d.title("Add Token")
        d.geometry("500x300")
        d.configure(fg_color=THEME["bg_dark"])
        
        ctk.CTkLabel(d, text="Add ERC20 Token", font=("Roboto", 18, "bold")).pack(pady=20)
        
        name = ctk.CTkEntry(d, placeholder_text="Token Name (e.g. MyToken)", width=400, height=40)
        name.pack(pady=10)
        addr = ctk.CTkEntry(d, placeholder_text="Contract Address (0x...)", width=400, height=40)
        addr.pack(pady=10)
        
        def save():
            if not name.get() or not addr.get(): return
            self.client.add_known_contract(addr.get().strip(), name.get().strip(), "token")
            d.destroy()
            self.switch_tab("Tokens")
            
        ctk.CTkButton(d, text="Add Token", command=save, width=200, height=45, fg_color=THEME["accent"]).pack(pady=20)

    def transfer_token_dialog(self, token):
        d = ctk.CTkToplevel(self)
        d.title(f"Transfer {token['name']}")
        d.geometry("500x350")
        d.configure(fg_color=THEME["bg_dark"])
        
        ctk.CTkLabel(d, text=f"Send {token['name']}", font=("Roboto", 18, "bold")).pack(pady=20)
        
        recv = ctk.CTkEntry(d, placeholder_text="Receiver Address", width=400, height=40)
        recv.pack(pady=10)
        amt = ctk.CTkEntry(d, placeholder_text="Amount", width=400, height=40)
        amt.pack(pady=10)
        
        def send():
            try:
                res = self.client.transfer_token(token["address"], recv.get().strip(), int(amt.get().strip()))
                if res["success"]:
                    d.destroy()
                    self.show_toast("Transfer Sent!")
                    self.switch_tab("Tokens")
                else:
                    messagebox.showerror("Error", res["message"])
            except Exception as e:
                messagebox.showerror("Error", str(e))
                
        ctk.CTkButton(d, text="Send Tokens", command=send, width=200, height=45, fg_color=THEME["accent"]).pack(pady=20)

    def render_nfts(self):
        # Header Actions
        header = ctk.CTkFrame(self.content_area, fg_color="transparent", height=60)
        header.pack(fill="x", pady=(0, 20))
        
        ctk.CTkButton(header, text="+ Add Collection", width=150, height=40, fg_color=THEME["accent"], 
                     command=self.add_nft_dialog).pack(side="left")
        
        ctk.CTkButton(header, text="Refresh List", width=120, height=40, fg_color="transparent", 
                     border_width=1, border_color=THEME["text_sub"], command=lambda: self.switch_tab("NFTs")).pack(side="left", padx=10)

        # NFT List
        scroll = ctk.CTkScrollableFrame(self.content_area, fg_color="transparent")
        scroll.pack(fill="both", expand=True)
        
        def load_nfts():
            try:
                nfts = self.client.get_known_contracts().get("nfts", [])
                if not nfts:
                    ctk.CTkLabel(scroll, text="No NFT collections found.", 
                                font=("Roboto", 16), text_color="gray").pack(pady=50)
                    return

                for n in nfts:
                    card = ctk.CTkFrame(scroll, fg_color=THEME["bg_card"], corner_radius=10, height=100)
                    card.pack(fill="x", pady=5)
                    
                    # Info
                    info = ctk.CTkFrame(card, fg_color="transparent")
                    info.pack(side="left", padx=20, pady=15)
                    ctk.CTkLabel(info, text=n["name"], font=("Roboto", 18, "bold")).pack(anchor="w")
                    ctk.CTkLabel(info, text=n["address"], font=("Courier", 11), text_color="gray").pack(anchor="w")
                    
                    # Balance
                    bal_frame = ctk.CTkFrame(card, fg_color="transparent")
                    bal_frame.pack(side="right", padx=20)
                    
                    bal = self.client.get_nft_balance(n["address"])
                    ctk.CTkLabel(bal_frame, text=f"{bal} Owned", font=("Roboto", 20, "bold")).pack(anchor="e")
                    
            except Exception as e:
                ctk.CTkLabel(scroll, text=f"Error loading NFTs: {e}", text_color=THEME["error"]).pack(pady=20)
        
        threading.Thread(target=load_nfts, daemon=True).start()

    def add_nft_dialog(self):
        d = ctk.CTkToplevel(self)
        d.title("Add NFT Collection")
        d.geometry("500x300")
        d.configure(fg_color=THEME["bg_dark"])
        
        ctk.CTkLabel(d, text="Add NFT Collection", font=("Roboto", 18, "bold")).pack(pady=20)
        
        name = ctk.CTkEntry(d, placeholder_text="Collection Name", width=400, height=40)
        name.pack(pady=10)
        addr = ctk.CTkEntry(d, placeholder_text="Contract Address (0x...)", width=400, height=40)
        addr.pack(pady=10)
        
        def save():
            if not name.get() or not addr.get(): return
            self.client.add_known_contract(addr.get().strip(), name.get().strip(), "nft")
            d.destroy()
            self.switch_tab("NFTs")
            
        ctk.CTkButton(d, text="Add Collection", command=save, width=200, height=45, fg_color=THEME["accent"]).pack(pady=20)

    def render_data(self):
        # Simple Key-Value Store Interface
        card = ctk.CTkFrame(self.content_area, fg_color=THEME["bg_card"], corner_radius=15)
        card.pack(fill="both", expand=True)
        
        # Store Data
        store_frame = ctk.CTkFrame(card, fg_color="transparent")
        store_frame.pack(fill="x", padx=20, pady=20)
        
        ctk.CTkLabel(store_frame, text="Store Data on Blockchain", font=("Roboto", 16, "bold")).pack(anchor="w", pady=(0, 10))
        
        key_entry = ctk.CTkEntry(store_frame, placeholder_text="Key", width=200, height=40)
        key_entry.pack(side="left", padx=(0, 10))
        
        # History Dropdown for Store
        saved_keys = self.client.get_data_keys()
        if saved_keys:
            def on_select_store(k):
                key_entry.delete(0, "end")
                key_entry.insert(0, k)
            
            combo_store = ctk.CTkComboBox(store_frame, values=saved_keys, command=on_select_store, width=150, height=40)
            combo_store.set("History")
            combo_store.pack(side="left", padx=(0, 10))
        
        val_entry = ctk.CTkEntry(store_frame, placeholder_text="Value (Data)", width=400, height=40)
        val_entry.pack(side="left", padx=(0, 10))
        
        def store():
            k, v = key_entry.get().strip(), val_entry.get().strip()
            if not k or not v: return self.log_message("Key and Value required", "error")
            
            def run():
                try:
                    res = self.client.store_data(k, v)
                    if res["success"]:
                        self.after(0, lambda: self.show_toast("Data Stored!"))
                        self.after(0, lambda: key_entry.delete(0, "end"))
                        self.after(0, lambda: val_entry.delete(0, "end"))
                        self.after(0, lambda: self.log_message(f"Data stored: {k}={v}", "success"))
                    else:
                        err = res["message"]
                        self.after(0, lambda m=err: self.log_message(m, "error"))
                except Exception as e:
                    err = str(e)
                    self.after(0, lambda m=err: self.log_message(m, "error"))
            threading.Thread(target=run, daemon=True).start()
            
        ctk.CTkButton(store_frame, text="Store", command=store, width=100, height=40, fg_color=THEME["accent"]).pack(side="left")
        
        # Retrieve Data
        get_frame = ctk.CTkFrame(card, fg_color="transparent")
        get_frame.pack(fill="x", padx=20, pady=40)
        
        ctk.CTkLabel(get_frame, text="Retrieve Data", font=("Roboto", 16, "bold")).pack(anchor="w", pady=(0, 10))
        
        get_key = ctk.CTkEntry(get_frame, placeholder_text="Key", width=200, height=40)
        get_key.pack(side="left", padx=(0, 10))
        
        # History Dropdown for Get
        if saved_keys:
            def on_select_get(k):
                get_key.delete(0, "end")
                get_key.insert(0, k)
            
            combo_get = ctk.CTkComboBox(get_frame, values=saved_keys, command=on_select_get, width=150, height=40)
            combo_get.set("History")
            combo_get.pack(side="left", padx=(0, 10))
        
        res_label = ctk.CTkLabel(get_frame, text="", font=("Courier", 14), text_color=THEME["success"])
        res_label.pack(side="left", padx=20)
        
        def get():
            k = get_key.get().strip()
            if not k: return
            
            def run():
                try:
                    val = self.client.get_data(k)
                    msg = f"Value: {val}" if val else "Value: Not Found"
                    self.after(0, lambda: res_label.configure(text=msg))
                    self.after(0, lambda: self.log_message(f"Retrieved {k}: {val}", "info"))
                except Exception as e:
                    err = str(e)
                    self.after(0, lambda m=err: self.log_message(m, "error"))
            
            threading.Thread(target=run, daemon=True).start()
            
        ctk.CTkButton(get_frame, text="Get", command=get, width=100, height=40, fg_color=THEME["bg_dark"]).pack(side="left")

    # === ADMIN PANEL ===
    def render_admin(self):
        # Main Card Container
        card = ctk.CTkFrame(self.content_area, fg_color=THEME["bg_card"], corner_radius=15)
        card.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Title
        title_frame = ctk.CTkFrame(card, fg_color="transparent")
        title_frame.pack(fill="x", padx=30, pady=20)
        ctk.CTkLabel(title_frame, text="👑 Super Admin Panel", font=("Roboto", 28, "bold"), 
                    text_color=THEME["accent"]).pack(side="left")
        
        # Check if admin is unlocked
        if not self.admin_unlocked:
            # Authentication Panel
            auth_frame = ctk.CTkFrame(card, fg_color=THEME["bg_dark"], corner_radius=10)
            auth_frame.pack(fill="both", expand=True, padx=30, pady=30)
            
            inner = ctk.CTkFrame(auth_frame, fg_color="transparent")
            inner.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.7)
            
            ctk.CTkLabel(inner, text="🔐 Admin Authentication", font=("Roboto", 24, "bold")).pack(pady=(0, 10))
            ctk.CTkLabel(inner, text="Enter System account mnemonic to unlock admin features", 
                        font=("Roboto", 13), text_color=THEME["text_sub"]).pack(pady=(0, 30))
            
            mnemonic_entry = ctk.CTkTextbox(inner, height=100, font=("Courier", 13), fg_color=THEME["bg_card"])
            mnemonic_entry.pack(fill="x", pady=(0, 20))
            
            status_label = ctk.CTkLabel(inner, text="", font=("Roboto", 12))
            status_label.pack(pady=(0, 10))
            
            def unlock():
                try:
                    mnemonic = mnemonic_entry.get("1.0", "end").strip()
                    if not mnemonic:
                        status_label.configure(text="Please enter a mnemonic", text_color=THEME["error"])
                        return
                    
                    # Load admin wallet
                    self.admin_wallet = self.client.load_admin_wallet(mnemonic)
                    self.admin_unlocked = True
                    
                    # Refresh the admin panel
                    self.show_toast("Admin Unlocked!")
                    self.switch_tab("Admin")
                    
                except Exception as e:
                    status_label.configure(text=f"Error: {str(e)}", text_color=THEME["error"])
            
            ctk.CTkButton(inner, text="Unlock Admin Panel", height=50, font=("Roboto", 16, "bold"),
                         fg_color=THEME["accent"], command=unlock).pack(fill="x")
            
        else:
            # Admin Panel (Unlocked)
            content = ctk.CTkScrollableFrame(card, fg_color="transparent")
            content.pack(fill="both", expand=True, padx=30, pady=(0, 30))
            
            # System Account Balance
            balance_card = ctk.CTkFrame(content, fg_color=THEME["bg_dark"], corner_radius=10)
            balance_card.pack(fill="x", pady=(0, 20))
            
            ctk.CTkLabel(balance_card, text="System Account Balance", 
                        font=("Roboto", 14), text_color=THEME["text_sub"]).pack(anchor="w", padx=20, pady=(20, 5))
            
            self.system_balance_label = ctk.CTkLabel(balance_card, text="Loading...", 
                                                     font=("Roboto", 36, "bold"), text_color=THEME["success"])
            self.system_balance_label.pack(anchor="w", padx=20, pady=(0, 20))
            
            # Load system balance
            def load_balance():
                try:
                    balance = self.client.get_system_balance()
                    self.after(0, lambda: self.system_balance_label.configure(
                        text=f"{balance:,.2f} COIN"))
                except Exception as e:
                    self.after(0, lambda: self.system_balance_label.configure(
                        text=f"Error: {str(e)}", text_color=THEME["error"]))
            
            threading.Thread(target=load_balance, daemon=True).start()
            
            # Funding Form
            form_card = ctk.CTkFrame(content, fg_color=THEME["bg_dark"], corner_radius=10)
            form_card.pack(fill="x", pady=(0, 20))
            
            form = ctk.CTkFrame(form_card, fg_color="transparent")
            form.pack(fill="both", padx=20, pady=20)
            
            ctk.CTkLabel(form, text="💰 Fund Wallet", font=("Roboto", 20, "bold")).pack(anchor="w", pady=(0, 20))
            
            # Target Address
            ctk.CTkLabel(form, text="Target Wallet Address", font=("Roboto", 14, "bold")).pack(anchor="w", pady=(0, 5))
            target_entry = ctk.CTkEntry(form, placeholder_text="0x...", height=45, font=("Courier", 14))
            target_entry.pack(fill="x", pady=(0, 20))
            
            # Amount
            ctk.CTkLabel(form, text="Amount (COIN)", font=("Roboto", 14, "bold")).pack(anchor="w", pady=(0, 5))
            amount_entry = ctk.CTkEntry(form, placeholder_text="0.00", height=45, font=("Roboto", 14))
            amount_entry.pack(fill="x", pady=(0, 30))
            
            # Status
            status_label = ctk.CTkLabel(form, text="", font=("Roboto", 12))
            status_label.pack(pady=(0, 10))
            
            # Fund Button
            def fund_wallet():
                try:
                    target = target_entry.get().strip()
                    amount = float(amount_entry.get().strip())
                    
                    if not target:
                        status_label.configure(text="Please enter target address", text_color=THEME["error"])
                        return
                    
                    if amount <= 0:
                        status_label.configure(text="Amount must be positive", text_color=THEME["error"])
                        return
                    
                    status_label.configure(text="Sending transaction...", text_color="white")
                    
                    def execute():
                        try:
                            result = self.client.admin_fund_wallet(self.admin_wallet, target, amount)
                            
                            if result["success"]:
                                self.after(0, lambda: status_label.configure(
                                    text=f"✓ Successfully funded {amount} COIN to {target[:10]}...", 
                                    text_color=THEME["success"]))
                                self.after(0, lambda: target_entry.delete(0, "end"))
                                self.after(0, lambda: amount_entry.delete(0, "end"))
                                self.after(0, lambda: self.show_toast("Funding Complete!"))
                                self.after(0, lambda: load_balance())  # Refresh balance
                                self.after(0, lambda: self.log_message(
                                    f"Admin funded {amount} COIN to {target}", "success"))
                            else:
                                self.after(0, lambda: status_label.configure(
                                    text=f"Error: {result['message']}", text_color=THEME["error"]))
                                self.after(0, lambda: self.log_message(
                                    f"Admin funding failed: {result['message']}", "error"))
                        except Exception as e:
                            err = str(e)
                            self.after(0, lambda: status_label.configure(
                                text=f"Error: {err}", text_color=THEME["error"]))
                            self.after(0, lambda: self.log_message(f"Admin funding error: {err}", "error"))
                    
                    threading.Thread(target=execute, daemon=True).start()
                    
                except ValueError:
                    status_label.configure(text="Invalid amount", text_color=THEME["error"])
                except Exception as e:
                    status_label.configure(text=f"Error: {str(e)}", text_color=THEME["error"])
            
            ctk.CTkButton(form, text="Fund Wallet", height=50, font=("Roboto", 16, "bold"),
                         fg_color=THEME["accent"], command=fund_wallet).pack(fill="x")
            
            # Logout Button
            logout_frame = ctk.CTkFrame(content, fg_color="transparent")
            logout_frame.pack(fill="x", pady=(20, 0))
            
            def logout():
                self.admin_wallet = None
                self.admin_unlocked = False
                self.show_toast("Admin Locked")
                self.switch_tab("Admin")
            
            ctk.CTkButton(logout_frame, text="🔒 Lock Admin Panel", height=40,
                         fg_color="transparent", border_width=2, border_color=THEME["text_sub"],
                         text_color=THEME["text_sub"], hover_color=THEME["bg_dark"],
                         command=logout).pack()

        
    def render_placeholder(self, title):
        frame = ctk.CTkFrame(self.content_area, fg_color=THEME["bg_card"], corner_radius=15)
        frame.pack(fill="both", expand=True)
        ctk.CTkLabel(frame, text=f"{title}\nComing Soon", font=("Roboto", 20), text_color="gray").place(relx=0.5, rely=0.5, anchor="center")

    # --- Background Tasks ---
    def start_auto_refresh(self):
        def loop():
            while True:
                try:
                    if hasattr(self, 'dash_balance_label'):
                        info = self.client.get_info()
                        self.dash_balance_label.configure(text=f"{info['balance']:.2f} COIN")
                        self.block_height_label.configure(text=f"Block: #{info.get('nonce', 0)}") # Using nonce as proxy for now
                except: pass
                time.sleep(5)
        threading.Thread(target=loop, daemon=True).start()

if __name__ == "__main__":
    app = ModernWalletGUI()
    app.mainloop()
