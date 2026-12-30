import tkinter as tk
from tkinter import ttk, messagebox


class GeradorTL1App:
    def __init__(self, root):
        self.root = root
        self.root.title("Gerador de Script TL1 - OLT Nokia")
        self.root.geometry("1000x720")

        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)

        self.criar_aba_pppoe()
        self.criar_aba_wifi()
        self.criar_aba_voz()
        self.criar_aba_l2l()
        self.criar_aba_bridge()
        self.criar_aba_outros_vendors()
        self.criar_aba_tv()

    def criar_area_saida(self, parent, acoes_botoes):
        btn_frame = ttk.Frame(parent)
        btn_frame.pack(fill="x", pady=6)

        txt = tk.Text(parent, height=16, font=("Consolas", 9), wrap="none")
        scroll_y = ttk.Scrollbar(parent, orient="vertical", command=txt.yview)
        scroll_x = ttk.Scrollbar(parent, orient="horizontal", command=txt.xview)
        txt.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)

        def acao_copiar():
            conteudo = txt.get("1.0", tk.END).strip()
            if conteudo:
                self.root.clipboard_clear()
                self.root.clipboard_append(conteudo)
                messagebox.showinfo("Copiado", "Script copiado para a área de transferência!")

        for texto_btn, fn in acoes_botoes:
            def _exec(func=fn):
                script = func()
                txt.delete("1.0", tk.END)
                txt.insert(tk.END, script)

            ttk.Button(btn_frame, text=texto_btn, command=_exec).pack(side="left", padx=4)

        ttk.Button(btn_frame, text="Copiar Tudo", command=acao_copiar).pack(side="left", padx=12)

        scroll_y.pack(side="right", fill="y")
        scroll_x.pack(side="bottom", fill="x")
        txt.pack(fill="both", expand=True, pady=4)
        return txt

    def add_field(self, parent, row, label, default="", combo_values=None):
        ttk.Label(parent, text=label).grid(row=row, column=0, sticky="w", padx=5, pady=2)
        var = tk.StringVar(value=default)
        if combo_values:
            widget = ttk.Combobox(parent, textvariable=var, values=combo_values, state="readonly", width=35)
        else:
            widget = ttk.Entry(parent, textvariable=var, width=38)
        widget.grid(row=row, column=1, sticky="w", padx=5, pady=2)
        return var

    def _ont_id(self):
        return (
            f"1-1-{self.pppoe_slot.get().strip()}-"
            f"{self.pppoe_pon.get().strip()}-"
            f"{self.pppoe_pos.get().strip()}"
        )

    # ---------------- ABA 1: PPPoE (sem Wi-Fi) ----------------
    def criar_aba_pppoe(self):
        frame = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(frame, text="Provisionamento PPPoE")

        form = ttk.Frame(frame)
        form.pack(fill="x")

        self.pppoe_tipo = self.add_field(
            form, 0, "Tipo da ONU:", "ROUTER_5Ghz",
            ["ROUTER_2.4Ghz", "ROUTER_5Ghz", "BRIDGE_PPPoE", "BRIDGE"]
        )
        self.pppoe_sn = self.add_field(form, 1, "Serial Number (ONT):", "ALCLFBCC1CD5")
        self.pppoe_slot = self.add_field(form, 2, "Slot GPON:", "4")
        self.pppoe_pon = self.add_field(form, 3, "Porta PON:", "7")
        self.pppoe_pos = self.add_field(form, 4, "Posição da ONU:", "52")
        self.pppoe_qos_up = self.add_field(form, 5, "Perfil QoS Upstream:", "HSI_1G_UP")
        self.pppoe_vlan = self.add_field(form, 6, "VLAN Cliente PPPoE:", "2002")
        self.pppoe_desc1 = self.add_field(form, 7, "Descrição 1 (Assinante):", "156541-525-P4-CJD-ANA MARIA BARBOSA")
        self.pppoe_desc2 = self.add_field(form, 8, "Descrição 2 (CTO/Data):", "LUCAS.LINO-23/12/26")
        self.pppoe_user = self.add_field(form, 9, "Usuário PPPoE:", "156541")
        self.pppoe_pass = self.add_field(form, 10, "Senha PPPoE:", "eixo123")

        ttk.Label(form, text="--- Opcionais / Gerência / Senhas Web ---", font=("Arial", 9, "bold")).grid(
            row=0, column=2, columnspan=2, pady=2
        )

        def add_right(row, label, default="", combo_values=None):
            ttk.Label(form, text=label).grid(row=row, column=2, sticky="w", padx=15, pady=2)
            var = tk.StringVar(value=default)
            if combo_values:
                w = ttk.Combobox(form, textvariable=var, values=combo_values, state="readonly", width=28)
            else:
                w = ttk.Entry(form, textvariable=var, width=31)
            w.grid(row=row, column=3, sticky="w", padx=5, pady=2)
            return var

        self.pppoe_vlan_ger = add_right(1, "VLAN Gerência ONU:", "10")
        self.pppoe_modo_ger = add_right(2, "Modo de Gerência:", "DHCP", ["DHCP", "IP FIXO"])
        self.pppoe_ip_ger = add_right(3, "IP Gerência (se Fixo):", "")
        self.pppoe_mask_ger = add_right(4, "Máscara (se Fixo):", "")
        self.pppoe_gw_ger = add_right(5, "Gateway (se Fixo):", "")
        self.pppoe_web_admin = add_right(6, "Senha Web AdminGPON:", "ALC#FGU")
        self.pppoe_web_user = add_right(7, "Senha Web userAdmin:", "G631990000")

        self.criar_area_saida(frame, [("Gerar Provisionamento", self.gerar_pppoe)])

    def gerar_pppoe(self):
        b2 = self.pppoe_tipo.get()
        b3 = self.pppoe_sn.get().strip()
        b4 = self.pppoe_slot.get().strip()
        b7 = self.pppoe_qos_up.get().strip()
        b8 = self.pppoe_vlan.get().strip()
        b9 = self.pppoe_desc1.get().strip()
        b10 = self.pppoe_desc2.get().strip()
        b11 = self.pppoe_user.get().strip()
        b12 = self.pppoe_pass.get().strip()
        b16 = self.pppoe_vlan_ger.get().strip()
        b17 = self.pppoe_modo_ger.get()
        b18 = self.pppoe_ip_ger.get().strip()
        b19 = self.pppoe_mask_ger.get().strip()
        b20 = self.pppoe_gw_ger.get().strip()
        b25 = self.pppoe_web_admin.get().strip()
        b26 = self.pppoe_web_user.get().strip()

        is_veip = b2 in ("ROUTER_2.4Ghz", "ROUTER_5Ghz", "BRIDGE_PPPoE")
        ont = self._ont_id()

        linhas = [
            "--- BUSCAR ONU NÃO PROVISIONADA ---",
            "RTRV-COND-PON::ALL:::NEWONT;",
            "RTRV-ALM-ALL::ALL:::MN,,NSA;",
            "",
            "--- PROVISIONAMENTO (SEM WI-FI) ---",
        ]

        extra_ent = (
            "OPTICSHIST=ENABLE,PLNDCFGFILE1=AUTO,DLCFGFILE1=AUTO,VOIPALLOWED=VEIP;"
            if is_veip else ";"
        )
        linhas.append(f'ENT-ONT::ONT-{ont}::::DESC1="{b9}",DESC2="{b10}",SERNUM={b3},SWVERPLND=AUTO,DLSW=AUTO,{extra_ent}')
        linhas.append(f"ED-ONT::ONT-{ont}:::::IS;")

        if is_veip:
            linhas.append(f"ENT-ONTCARD::ONTCARD-{ont}-14:::VEIP,1,0::IS;")
            linhas.append(f"ENT-LOGPORT::ONTL2UNI-{ont}-14-1:::;")
            linhas.append(f"ED-ONTVEIP::ONTVEIP-{ont}-14-1:::::IS;")
            linhas.append(f"SET-QOS-USQUEUE::ONTL2UNIQ-{ont}-14-1-0::::USBWPROFNAME={b7};")
            linhas.append(f"SET-VLANPORT::ONTL2UNI-{ont}-14-1:::MAXNUCMACADR=4,CMITMAXNUMMACADDR=1;")
            linhas.append(f"ENT-VLANEGPORT::ONTL2UNI-{ont}-14-1:::0,{b8}:PORTTRANSMODE=SINGLETAGGED;")
            linhas.append(f"ENT-VLANEGPORT::ONTL2UNI-{ont}-14-1:::0,{b16}:PORTTRANSMODE=SINGLETAGGED;")
            linhas.append(f"ENT-HGUTR069-SPARAM::HGUTR069SPARAM-{ont}-1::::PARAMNAME=InternetGatewayDevice.WANDevice.1.WANConnectionDevice.1.X_CT-COM_WANGponLinkConfig.VLANIDMark,PARAMVALUE={b8};")
            linhas.append(f'ENT-HGUTR069-SPARAM::HGUTR069SPARAM-{ont}-2::::PARAMNAME=InternetGatewayDevice.WANDevice.1.WANConnectionDevice.1.WANPPPConnection.1.Username,PARAMVALUE="{b11}";')
            linhas.append(f"ENT-HGUTR069-SPARAM::HGUTR069SPARAM-{b4}-9::::PARAMNAME=InternetGatewayDevice.WANDevice.1.WANConnectionDevice.1.X_CT-COM_WANGponLinkConfig.P_802-1pMark,PARAMVALUE=0;")
            linhas.append(f'ENT-HGUTR069-SPARAM::HGUTR069SPARAM-{ont}-3::::PARAMNAME=InternetGatewayDevice.WANDevice.1.WANConnectionDevice.1.WANPPPConnection.1.Password,PARAMVALUE="{b12}";')
            linhas.append(f"ENT-HGUTR069-SPARAM::HGUTR069SPARAM-{ont}-23::::PARAMNAME=InternetGatewayDevice.WANDevice.1.WANConnectionDevice.3.X_CT-COM_WANGponLinkConfig.VLANIDMark,PARAMVALUE={b16};")
            if b17 == "IP FIXO":
                linhas.append(f"ENT-HGUTR069-SPARAM::HGUTR069SPARAM-{ont}-24::::PARAMNAME=InternetGatewayDevice.WANDevice.1.WANConnectionDevice.3.WANIPConnection.1.AddressingType,PARAMVALUE=Static;")
                linhas.append(f"ENT-HGUTR069-SPARAM::HGUTR069SPARAM-{ont}-25::::PARAMNAME=InternetGatewayDevice.WANDevice.1.WANConnectionDevice.3.WANIPConnection.1.ExternalIPAddress,PARAMVALUE={b18};")
                linhas.append(f"ENT-HGUTR069-SPARAM::HGUTR069SPARAM-{ont}-26::::PARAMNAME=InternetGatewayDevice.WANDevice.1.WANConnectionDevice.3.WANIPConnection.1.SubnetMask,PARAMVALUE={b19};")
                linhas.append(f"ENT-HGUTR069-SPARAM::HGUTR069SPARAM-{ont}-27::::PARAMNAME=InternetGatewayDevice.WANDevice.1.WANConnectionDevice.3.WANIPConnection.1.DefaultGateway,PARAMVALUE={b20};")
            linhas.append(f'ENT-HGUTR069-SPARAM::HGUTR069SPARAM-{ont}-8::::PARAMNAME=InternetGatewayDevice.X_Authentication.WebAccount.Password,PARAMVALUE="{b25}";')
            linhas.append(f'ENT-HGUTR069-SPARAM::HGUTR069SPARAM-{ont}-9::::PARAMNAME=InternetGatewayDevice.X_Authentication.Account.Password,PARAMVALUE="{b26}";')
        else:
            linhas.append(f"ENT-ONTCARD::ONTCARD-{ont}-1:::10_100BASET,1,0::IS;")
            linhas.append(f"ENT-LOGPORT::ONTL2UNI-{ont}-1-1:::;")
            linhas.append(f"ED-ONTVEIP::ONTVEIP-{ont}-1-1:::::IS;")
            linhas.append(f"SET-QOS-USQUEUE::ONTL2UNIQ-{ont}-1-1-0::::USBWPROFNAME={b7};")
            linhas.append(f"SET-VLANPORT::ONTL2UNI-{ont}-1-1:::MAXNUCMACADR=32,CMITMAXNUMMACADDR=1;")
            linhas.append(f"ENT-VLANEGPORT::ONTL2UNI-{ont}-1-1:::0,{b8}:PORTTRANSMODE=UNTAGGED;")
            linhas.append(f"SET-VLANPORT::ONTL2UNI-{ont}-1-1:::DEFAULTCVLAN={b8};")
            linhas.append(f"ENT-HGUTR069-SPARAM::HGUTR069SPARAM-{b4}-9::::PARAMNAME=InternetGatewayDevice.WANDevice.1.WANConnectionDevice.1.X_CT-COM_WANGponLinkConfig.P_802-1pMark,PARAMVALUE=0;")

        linhas += [
            "",
            "--- REINICIAR / REMOVER ONT ---",
            f"INIT-SYS::ONT--{ont}:::11;",
            f"ED-ONT::ONT-{ont}:::::OOS;",
            f"DLT-ONT::ONT-{ont}::;",
        ]
        return "\n".join(linhas)

    # ---------------- ABA 2: ALTERAÇÃO WI-FI (separada) ----------------
    def criar_aba_wifi(self):
        frame = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(frame, text="Alteração Wi-Fi")

        info = ttk.Label(
            frame,
            text="Usa Slot, PON, Posição e Tipo da ONU configurados na aba 'Provisionamento PPPoE'.",
            foreground="#444444"
        )
        info.pack(anchor="w", pady=(0, 8))

        form = ttk.Frame(frame)
        form.pack(fill="x")

        self.wifi_ssid24 = self.add_field(form, 0, "SSID 2.4GHz:", "ALMA HOTEL RECEPCAO")
        self.wifi_pass24 = self.add_field(form, 1, "Senha SSID 2.4GHz:", "Leveza3#")
        self.wifi_ssid5 = self.add_field(form, 2, "SSID 5GHz:", "ALMA HOTEL RECEPCAO 5G")
        self.wifi_pass5 = self.add_field(form, 3, "Senha SSID 5GHz:", "Leveza3#")

        self.criar_area_saida(frame, [
            ("Criar Wi-Fi (ENT)", self.gerar_wifi_ent),
            ("Editar Wi-Fi (ED)", self.gerar_wifi_ed),
            ("Remover Wi-Fi (DLT)", self.gerar_wifi_dlt),
        ])

    def _wifi_flags(self):
        tipo = self.pppoe_tipo.get()
        return tipo in ("ROUTER_2.4Ghz", "ROUTER_5Ghz"), tipo == "ROUTER_5Ghz"

    def gerar_wifi_ent(self):
        has_24, has_5 = self._wifi_flags()
        if not has_24:
            return "# Tipo da ONU selecionado não suporta Wi-Fi (selecione ROUTER_2.4Ghz ou ROUTER_5Ghz)."
        ont = self._ont_id()
        linhas = [
            f'ENT-HGUTR069-SPARAM::HGUTR069SPARAM-{ont}-4::::PARAMNAME=InternetGatewayDevice.LANDevice.1.WLANConfiguration.1.SSID,PARAMVALUE="{self.wifi_ssid24.get().strip()}";',
            f'ENT-HGUTR069-SPARAM::HGUTR069SPARAM-{ont}-5::::PARAMNAME=InternetGatewayDevice.LANDevice.1.WLANConfiguration.1.PreSharedKey.1.PreSharedKey,PARAMVALUE="{self.wifi_pass24.get().strip()}";',
        ]
        if has_5:
            linhas += [
                f'ENT-HGUTR069-SPARAM::HGUTR069SPARAM-{ont}-6::::PARAMNAME=InternetGatewayDevice.LANDevice.1.WLANConfiguration.5.SSID,PARAMVALUE="{self.wifi_ssid5.get().strip()}";',
                f'ENT-HGUTR069-SPARAM::HGUTR069SPARAM-{ont}-7::::PARAMNAME=InternetGatewayDevice.LANDevice.1.WLANConfiguration.5.PreSharedKey.1.PreSharedKey,PARAMVALUE="{self.wifi_pass5.get().strip()}";',
            ]
        return "\n".join(linhas)

    def gerar_wifi_ed(self):
        has_24, has_5 = self._wifi_flags()
        if not has_24:
            return "# Tipo da ONU selecionado não suporta Wi-Fi (selecione ROUTER_2.4Ghz ou ROUTER_5Ghz)."
        ont = self._ont_id()
        linhas = [
            f'ED-HGUTR069-SPARAM::HGUTR069SPARAM-{ont}-4::::PARAMVALUE="{self.wifi_ssid24.get().strip()}";',
            f'ED-HGUTR069-SPARAM::HGUTR069SPARAM-{ont}-5::::PARAMVALUE="{self.wifi_pass24.get().strip()}";',
        ]
        if has_5:
            linhas += [
                f'ED-HGUTR069-SPARAM::HGUTR069SPARAM-{ont}-6::::PARAMVALUE="{self.wifi_ssid5.get().strip()}";',
                f'ED-HGUTR069-SPARAM::HGUTR069SPARAM-{ont}-7::::PARAMVALUE="{self.wifi_pass5.get().strip()}";',
            ]
        return "\n".join(linhas)

    def gerar_wifi_dlt(self):
        has_24, has_5 = self._wifi_flags()
        if not has_24:
            return "# Tipo da ONU selecionado não suporta Wi-Fi."
        ont = self._ont_id()
        linhas = [
            f"DLT-HGUTR069-SPARAM::HGUTR069SPARAM-{ont}-4;",
            f"DLT-HGUTR069-SPARAM::HGUTR069SPARAM-{ont}-5;",
        ]
        if has_5:
            linhas += [
                f"DLT-HGUTR069-SPARAM::HGUTR069SPARAM-{ont}-6;",
                f"DLT-HGUTR069-SPARAM::HGUTR069SPARAM-{ont}-7;",
            ]
        return "\n".join(linhas)

    # ---------------- ABA 3: VOZ ----------------
    def criar_aba_voz(self):
        frame = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(frame, text="Provisionamento VOZ")
        form = ttk.Frame(frame)
        form.pack(fill="x")

        self.voz_qos = self.add_field(form, 0, "Perfil QoS Upstream VOZ:", "VOIP_UP_512K")
        self.voz_vlan = self.add_field(form, 1, "VLAN VOZ:", "8")
        self.voz_domain = self.add_field(form, 2, "User Agent Domain:", "149.78.216.15")
        self.voz_sip = self.add_field(form, 3, "IP do SIP Server:", "149.78.216.15")
        self.voz_user = self.add_field(form, 4, "Usuário autenticação SIP:", "3015")
        self.voz_pass = self.add_field(form, 5, "Senha autenticação SIP:", "31x073l3c0m")
        self.voz_fxs = self.add_field(form, 6, "Porta FXS:", "1", ["1", "2"])
        self.voz_auth = self.add_field(form, 7, "Método de Autenticação:", "DHCP", ["DHCP", "IP FIXO"])
        self.voz_ip = self.add_field(form, 8, "IP do telefone (se Fixo):", "")
        self.voz_mask = self.add_field(form, 9, "Máscara (se Fixo):", "")
        self.voz_gw = self.add_field(form, 10, "Gateway (se Fixo):", "")
        self.voz_dns = self.add_field(form, 11, "DNS 1 (se Fixo):", "")

        self.criar_area_saida(frame, [("Gerar Script VOZ", self.gerar_voz)])

    def gerar_voz(self):
        ont = self._ont_id()
        tipo = self.pppoe_tipo.get()
        is_router = tipo in ("ROUTER_2.4Ghz", "ROUTER_5Ghz")
        fxs = self.voz_fxs.get().strip()
        p = ("14", "15", "16", "17", "18", "19", "20", "21", "22") if fxs == "1" else ("27", "28", "29", "30", "31", "32", "33", "34", "35")

        linhas = [
            f"SET-QOS-USQUEUE::ONTL2UNIQ-{ont}-{'14-1-5' if is_router else '1-1-5'}::::USBWPROFNAME={self.voz_qos.get().strip()};",
            (
                f"ENT-VLANEGPORT::ONTL2UNI-{ont}-14-1:::0,{self.voz_vlan.get().strip()}:PORTTRANSMODE=SINGLETAGGED;"
                if is_router else
                f"SET-VLANPORT::ONTL2UNI-{ont}-1-1:::DEFAULTCVLAN={self.pppoe_vlan.get().strip()};"
            ),
            f"ENT-HGUTR069-SPARAM::HGUTR069SPARAM-{ont}-10::::PARAMNAME=InternetGatewayDevice.Services.VoiceService.1.VoiceProfile.1.SIP.OutboundProxy,PARAMVALUE={self.voz_sip.get().strip()};",
            f"ENT-HGUTR069-SPARAM::HGUTR069SPARAM-{ont}-11::::PARAMNAME=InternetGatewayDevice.Services.VoiceService.1.VoiceProfile.1.SIP.ProxyServer,PARAMVALUE={self.voz_sip.get().strip()};",
            f"ENT-HGUTR069-SPARAM::HGUTR069SPARAM-{ont}-12::::PARAMNAME=InternetGatewayDevice.Services.VoiceService.1.VoiceProfile.1.SIP.RegistrarServer,PARAMVALUE={self.voz_sip.get().strip()};",
            f'ENT-HGUTR069-SPARAM::HGUTR069SPARAM-{ont}-13::::PARAMNAME=InternetGatewayDevice.Services.VoiceService.1.VoiceProfile.1.SIP.UserAgentDomain,PARAMVALUE="{self.voz_domain.get().strip()}";',
            f"ENT-HGUTR069-SPARAM::HGUTR069SPARAM-{ont}-{p[0]}::::PARAMNAME=InternetGatewayDevice.Services.VoiceService.1.VoiceProfile.1.Line.{fxs}.Enable,PARAMVALUE=Enabled;",
            f"ENT-HGUTR069-SPARAM::HGUTR069SPARAM-{ont}-{p[1]}::::PARAMNAME=InternetGatewayDevice.Services.VoiceService.1.VoiceProfile.1.Line.{fxs}.DirectoryNumber,PARAMVALUE={self.voz_user.get().strip()};",
            f"ENT-HGUTR069-SPARAM::HGUTR069SPARAM-{ont}-{p[2]}::::PARAMNAME=InternetGatewayDevice.Services.VoiceService.1.VoiceProfile.1.Line.{fxs}.SIP.AuthUserName,PARAMVALUE={self.voz_user.get().strip()};",
            f"ENT-HGUTR069-SPARAM::HGUTR069SPARAM-{ont}-{p[3]}::::PARAMNAME=InternetGatewayDevice.Services.VoiceService.1.VoiceProfile.1.Line.{fxs}.SIP.AuthPassword,PARAMVALUE={self.voz_pass.get().strip()};",
        ]
        if self.voz_auth.get() != "DHCP":
            linhas += [
                f"ENT-HGUTR069-SPARAM::HGUTR069SPARAM-{ont}-{p[4]}::::PARAMNAME=InternetGatewayDevice.WANDevice.1.WANConnectionDevice.2.WANIPConnection.1.AddressingType,PARAMVALUE=Static;",
                f"ENT-HGUTR069-SPARAM::HGUTR069SPARAM-{ont}-{p[5]}::::PARAMNAME=InternetGatewayDevice.WANDevice.1.WANConnectionDevice.2.WANIPConnection.1.ExternalIPAddress,PARAMVALUE={self.voz_ip.get().strip()};",
                f"ENT-HGUTR069-SPARAM::HGUTR069SPARAM-{ont}-{p[6]}::::PARAMNAME=InternetGatewayDevice.WANDevice.1.WANConnectionDevice.2.WANIPConnection.1.SubnetMask,PARAMVALUE={self.voz_mask.get().strip()};",
                f"ENT-HGUTR069-SPARAM::HGUTR069SPARAM-{ont}-{p[7]}::::PARAMNAME=InternetGatewayDevice.WANDevice.1.WANConnectionDevice.2.WANIPConnection.1.DefaultGateway,PARAMVALUE={self.voz_gw.get().strip()};",
                f"ENT-HGUTR069-SPARAM::HGUTR069SPARAM-{ont}-{p[8]}::::PARAMNAME=InternetGatewayDevice.WANDevice.1.WANConnectionDevice.2.WANIPConnection.1.DNSServers,PARAMVALUE={self.voz_dns.get().strip()};",
            ]
        linhas += ["", "--- REMOVER CONFIGURAÇÃO DE VOZ ---"]
        r = range(10, 23) if fxs == "1" else range(23, 36)
        linhas += [f"DLT-HGUTR069-SPARAM::HGUTR069SPARAM-{ont}-{i};" for i in r]
        return "\n".join(linhas)

    # ---------------- ABA 4: L2L-QinQ ----------------
    def criar_aba_l2l(self):
        frame = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(frame, text="L2L-QinQ")
        form = ttk.Frame(frame)
        form.pack(fill="x")

        self.l2l_lan = self.add_field(form, 0, "Porta LAN:", "2", ["1", "2", "3", "4"])
        self.l2l_up = self.add_field(form, 1, "Perfil Banda Upstream:", "HSI_100M_UP")
        self.l2l_down = self.add_field(form, 2, "Perfil Banda Downstream:", "HSI_15M_DOWN")
        self.l2l_serv = self.add_field(form, 3, "Serviço:", "QinQ", ["QinQ", "VLAN"])
        self.l2l_svlan = self.add_field(form, 4, "VLAN Transporte / VLAN:", "12")
        self.l2l_cvlan = self.add_field(form, 5, "Customer VLAN (se QinQ):", "0")

        self.criar_area_saida(frame, [("Gerar Script L2L", self.gerar_l2l)])

    def gerar_l2l(self):
        ont = self._ont_id()
        lan = self.l2l_lan.get().strip()
        is_qinq = self.l2l_serv.get() == "QinQ"
        svlan = self.l2l_svlan.get().strip()
        cvlan = self.l2l_cvlan.get().strip()
        idx = {"1": "35", "2": "34", "3": "33", "4": "32"}.get(lan, "32")

        v_eg = f"{svlan},{cvlan}" if is_qinq else f"0,{svlan}"
        v_set = f"DEFAULTSVLAN={svlan},DEFAULTCVLAN={cvlan}" if is_qinq else f"DEFAULTCVLAN={svlan}"

        return "\n".join([
            f"ENT-ONTCARD::ONTCARD-{ont}-1:::10_100BASET,4,0::IS;",
            f"ENT-LOGPORT::ONTL2UNI-{ont}-1-{lan}:::;",
            f"ED-ONTVEIP::ONTVEIP-{ont}-1-{lan}:::::IS;",
            f"SET-QOS-USQUEUE::ONTL2UNIQ-{ont}-1-{lan}-0::::USBWPROFNAME={self.l2l_up.get().strip()};",
            f"SET-QOS-DSQUEUE::ONTL2UNIQ-{ont}-1-{lan}-0::::SHAPERPROFNAME={self.l2l_down.get().strip()};",
            f"SET-VLANPORT::ONTL2UNI-{ont}-1-{lan}:::MAXNUCMACADR=32,CMITMAXNUMMACADDR=1;",
            f"ENT-VLANEGPORT::ONTL2UNI-{ont}-1-{lan}:::{v_eg}:PORTTRANSMODE=UNTAGGED;",
            f"SET-VLANPORT::ONTL2UNI-{ont}-1-{lan}:::{v_set};",
            f"ENT-HGUTR069-SPARAM::HGUTR069SPARAM-{ont}-{idx}::::PARAMNAME=InternetGatewayDevice.X_ASB_COM_EthPort.EthPort.{lan}.isTr069Domain,PARAMVALUE=false;",
            "",
            "--- REMOVER CONFIGURAÇÕES ---",
            f"DLT-VLANEGPORT::ONTL2UNI-{ont}-1-{lan}:::{v_eg};",
            f"DLT-LOGPORT::ONTL2UNI-{ont}-1-{lan}::;",
            f"ED-ONTCARD::ONTCARD-{ont}-1:::,::OOS;",
            f"DLT-ONTCARD::ONTCARD-{ont}-1::;",
            f"ED-HGUTR069-SPARAM::HGUTR069SPARAM-{ont}-{idx}::::PARAMVALUE=true;",
        ])

    # ---------------- ABA 5: ONU WIFI em Bridge ----------------
    def criar_aba_bridge(self):
        frame = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(frame, text="ONU WIFI em Bridge")
        form = ttk.Frame(frame)
        form.pack(fill="x")

        self.br_lan = self.add_field(form, 0, "Porta LAN:", "1", ["1", "2", "3", "4"])
        self.br_up = self.add_field(form, 1, "Perfil Banda Upstream:", "HSI_1G_UP")
        self.br_tipo = self.add_field(form, 2, "Tipo de VLAN:", "COMUM", ["COMUM", "DUPLO TAG"])
        self.br_vlan = self.add_field(form, 3, "VLAN (ou Transporte):", "2002")
        self.br_cvlan = self.add_field(form, 4, "Customer VLAN (se Duplo Tag):", "")

        self.criar_area_saida(frame, [("Gerar Script Bridge", self.gerar_bridge)])

    def gerar_bridge(self):
        ont = self._ont_id()
        lan = self.br_lan.get().strip()
        is_dt = self.br_tipo.get() == "DUPLO TAG"
        vlan = self.br_vlan.get().strip()
        cvlan = self.br_cvlan.get().strip()
        idx = {"1": "35", "2": "34", "3": "33", "4": "32"}.get(lan, "32")

        v_eg = f"{vlan},{cvlan}" if is_dt else f"0,{vlan}"
        v_set = f"DEFAULTSVLAN={vlan},DEFAULTCVLAN={cvlan}" if is_dt else f"DEFAULTCVLAN={vlan}"

        return "\n".join([
            f"ENT-ONTCARD::ONTCARD-{ont}-1:::10_100BASET,4,0::IS;",
            f"ENT-LOGPORT::ONTL2UNI-{ont}-1-{lan}:::;",
            f"ED-ONTVEIP::ONTVEIP-{ont}-1-{lan}:::::IS;",
            f"SET-QOS-USQUEUE::ONTL2UNIQ-{ont}-1-{lan}-0::::USBWPROFNAME={self.br_up.get().strip()};",
            f"SET-VLANPORT::ONTL2UNI-{ont}-1-{lan}:::MAXNUCMACADR=32,CMITMAXNUMMACADDR=1;",
            f"ENT-VLANEGPORT::ONTL2UNI-{ont}-1-{lan}:::{v_eg}:PORTTRANSMODE=UNTAGGED;",
            f"SET-VLANPORT::ONTL2UNI-{ont}-1-{lan}:::{v_set};",
            f"ENT-HGUTR069-SPARAM::HGUTR069SPARAM-{ont}-{idx}::::PARAMNAME=InternetGatewayDevice.X_ASB_COM_EthPort.EthPort.{lan}.isTr069Domain,PARAMVALUE=false;",
            "",
            "--- REMOVER CONFIGURAÇÕES ---",
            f"DLT-VLANEGPORT::ONTL2UNI-{ont}-1-{lan}:::{v_eg};",
            f"DLT-LOGPORT::ONTL2UNI-{ont}-1-{lan}::;",
            f"ED-ONTCARD::ONTCARD-{ont}-1:::,::OOS;",
            f"DLT-ONTCARD::ONTCARD-{ont}-1::;",
            f"ED-HGUTR069-SPARAM::HGUTR069SPARAM-{ont}-{idx}::::PARAMVALUE=true;",
        ])

    # ---------------- ABA 6: Outros Vendors ----------------
    def criar_aba_outros_vendors(self):
        frame = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(frame, text="ONU de outros vendors")
        form = ttk.Frame(frame)
        form.pack(fill="x")

        modelos = [
            "Bridge - Qualquer Fabricante",
            "Furukawa Router - modelo: ONT 1100",
            "Huawei Router - modelo: 8121",
            "Huawei Router - modelo: 8145",
            "Huawei Router - modelo: 8245",
            "TPLink Router - modelo: XR500v",
            "Parks Router - modelo: 410",
            "Parks Bridge - modelo: 1100",
            "Nokia China Telecom - modelo: G-140W-C",
            "Multilaser ZTE - modelo: F670",
            "Intelbras Bridge - modelo: 110",
            "Intelbras Router - modelo: 142N G",
            "NOKIA GPON 2425G-B",
            "Askey HGU Vivo - modelo: RTF3505VW",
            "2Flex ONT GPON AC1200",
            "Nokia G140W-ME",
            "V.SOL HG323DAC",
            "Technicolor Router - FGA2232",
            "Technicolor Router - FGA2110",
            "ONU GPON FASTLINK - FLTSF004-TG",
        ]
        self.ov_modelo = self.add_field(form, 0, "Modelo da ONU:", modelos[0], modelos)
        self.ov_slot = self.add_field(form, 1, "SLOT:", "4")
        self.ov_pon = self.add_field(form, 2, "PON:", "7")
        self.ov_pos = self.add_field(form, 3, "Posição da ONU:", "48")
        self.ov_sn = self.add_field(form, 4, "Serial Number ONU:", "FHTT2D2D9D10")
        self.ov_vlan = self.add_field(form, 5, "VLAN de Dados:", "2002")
        self.ov_desc1 = self.add_field(form, 6, "Descrição 1:", "133093-503-P1-CJD-ANA MARIA SILVA COSTA")
        self.ov_desc2 = self.add_field(form, 7, "Descrição 2:", "LUCASLINO-23/12/2026")

        self.criar_area_saida(frame, [("Gerar Script Outros Vendors", self.gerar_outros_vendors)])

    def gerar_outros_vendors(self):
        m = self.ov_modelo.get()
        ont = f"1-1-{self.ov_slot.get().strip()}-{self.ov_pon.get().strip()}-{self.ov_pos.get().strip()}"
        vlan = self.ov_vlan.get().strip()

        card_map = {
            "Furukawa Router - modelo: ONT 1100": "4",
            "Intelbras Router - modelo: 142N G": "4",
            "Technicolor Router - FGA2110": "3",
            "Bridge - Qualquer Fabricante": "1",
            "Askey HGU Vivo - modelo: RTF3505VW": "1",
            "Nokia China Telecom - modelo: G-140W-C": "14",
            "Nokia G140W-ME": "14",
            "Parks Router - modelo: 410": "7",
            "Multilaser ZTE - modelo: F670": "7",
            "Intelbras Bridge - modelo: 110": "5",
            "Parks Bridge - modelo: 1100": "2",
        }
        card = card_map.get(m, "6")

        bridges_10_100 = (
            "Bridge - Qualquer Fabricante",
            "Askey HGU Vivo - modelo: RTF3505VW",
            "Intelbras Bridge - modelo: 110",
            "Parks Bridge - modelo: 1100",
        )
        card_type = "10_100BASET,1,0::IS;" if m in bridges_10_100 else "VEIP,1,0::IS;"
        mode = (
            "UNTAGGED"
            if m in ("Bridge - Qualquer Fabricante", "Intelbras Bridge - modelo: 110", "Parks Bridge - modelo: 1100")
            else "SINGLETAGGED"
        )
        def_card = {
            "Bridge - Qualquer Fabricante": "1",
            "Askey HGU Vivo - modelo: RTF3505VW": "1",
            "Intelbras Bridge - modelo: 110": "5",
            "Parks Bridge - modelo: 1100": "2",
        }.get(m, "6")

        return "\n".join([
            f'ENT-ONT::ONT-{ont}::::DESC1="{self.ov_desc1.get().strip()}",DESC2="{self.ov_desc2.get().strip()}",SERNUM={self.ov_sn.get().strip()},SWVERPLND=DISABLED;',
            f"ED-ONT::ONT-{ont}:::::IS;",
            f"ENT-ONTCARD::ONTCARD-{ont}-{card}:::{card_type}",
            f"ENT-LOGPORT::ONTL2UNI-{ont}-{card}-1:::;",
            f"ED-ONTVEIP::ONTVEIP-{ont}-{card}-1:::::IS;",
            f"SET-QOS-USQUEUE::ONTL2UNIQ-{ont}-{card}-1-0::::USBWPROFNAME=HSI_1G_UP;",
            f"SET-VLANPORT::ONTL2UNI-{ont}-{card}-1:::MAXNUCMACADR=32,CMITMAXNUMMACADDR=1;",
            f"ENT-VLANEGPORT::ONTL2UNI-{ont}-{card}-1:::0,{vlan}:PORTTRANSMODE={mode};",
            f"SET-VLANPORT::ONTL2UNI-{ont}-{def_card}-1:::DEFAULTCVLAN={vlan};",
        ])

    # ---------------- ABA 7: Provisionamento de TV ----------------
    def criar_aba_tv(self):
        frame = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(frame, text="Provisionamento de TV")
        form = ttk.Frame(frame)
        form.pack(fill="x")

        self.tv_modo = self.add_field(form, 0, "Modo de configuração da LAN:", "BRIDGE MODE", ["BRIDGE MODE", "ROUTER MODE"])
        self.tv_lan = self.add_field(form, 1, "Porta LAN (Setup Box):", "1", ["1", "2", "3", "4"])
        self.tv_vlan = self.add_field(form, 2, "VLAN de IPTV:", "2900")
        self.tv_up = self.add_field(form, 3, "Perfil Banda Upstream IPTV:", "HSI_1G_UP")

        self.criar_area_saida(frame, [("Gerar Script TV", self.gerar_tv)])

    def gerar_tv(self):
        ont = self._ont_id()
        is_br = self.tv_modo.get() == "BRIDGE MODE"
        lan = self.tv_lan.get().strip()
        vlan = self.tv_vlan.get().strip()
        up = self.tv_up.get().strip()
        port = f"1-{lan}" if is_br else "14-1"

        linhas = [
            f"ENT-ONTCARD::ONTCARD-{ont}-{'1:::10_100BASET,4,0::IS;' if is_br else '14:::VEIP,1,0::IS;'}",
            f"ENT-LOGPORT::ONTL2UNI-{ont}-{port}:::;",
            f"ED-ONTVEIP::ONTVEIP-{ont}-{port}:::::IS;",
            f"SET-QOS-USQUEUE::ONTL2UNIQ-{ont}-{port}-4::::USBWPROFNAME={up};",
            f"SET-VLANPORT::ONTL2UNI-{ont}-{port}:::MAXNUCMACADR=32,CMITMAXNUMMACADDR=1;",
            f"ENT-VLANEGPORT::ONTL2UNI-{ont}-{port}:::0,{vlan}:PORTTRANSMODE={'UNTAGGED' if is_br else 'SINGLETAGGED'};",
        ]
        if is_br:
            linhas.append(f"SET-VLANPORT::ONTL2UNI-{ont}-1-{lan}:::DEFAULTCVLAN={vlan};")
        linhas.append(f"ENT-IGMPCHN::ONTVPORT-{ont}-{port}-0-{vlan}:::MAXNUMGROUP=64,PERMISSION=1,PREPERMISSION=1-1024,ONTSIG=ENABLE;")
        if is_br:
            linhas.append(f"ENT-HGUTR069-SPARAM::HGUTR069SPARAM-{ont}-19::::PARAMNAME=InternetGatewayDevice.X_ASB_COM_EthPort.EthPort.{lan}.isTr069Domain,PARAMVALUE=false;")
        else:
            linhas.append(f"ENT-HGUTR069-SPARAM::HGUTR069SPARAM-{ont}-19::::PARAMNAME=InternetGatewayDevice.WANDevice.1.WANConnectionDevice.2.X_CT-COM_WANGponLinkConfig.VLANIDMark,PARAMVALUE={vlan};")
        return "\n".join(linhas)


if __name__ == "__main__":
    root = tk.Tk()
    app = GeradorTL1App(root)
    root.mainloop()
