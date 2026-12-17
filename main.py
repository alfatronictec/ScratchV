# SPDX-License-Identifier: GPL-3.0-or-later
#
# ScratchV
# Copyright (C) 2026 Eduardo Pereira

import os
import sys
import time
import customtkinter as ctk
from tkinter import filedialog
from PIL import Image, ImageTk, ImageEnhance
from core import load_sb3, gerar_codigo_python
import subprocess

# Comando Pyinstaller
# pyinstaller --onefile --noconsole --icon=images/icon.ico --add-data "images;images" main.py

idioma = "pt"
modo = "riscv"
codigo_python = 0

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

# ===============================
# Configuração do tema
# ===============================
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# ===============================
# Criação da janela
# ===============================
janela = ctk.CTk()
janela.title("ScratchV")
janela.iconbitmap(resource_path("images/icon.ico"))
janela.geometry("700x400")
janela.minsize(500, 250)
janela.maxsize(900, 600)
janela.resizable(True, True)

# ===============================
# Funções de idioma
# ===============================

def carregar_bandeira(path, size=(30, 20)):
    img = Image.open(resource_path(path)).resize(size)

    colorida = ImageTk.PhotoImage(img)

    cinza = ImageEnhance.Color(img).enhance(0.0)
    cinza = ImageTk.PhotoImage(cinza)

    return colorida, cinza


def selecionar_idioma(novo):
    global idioma
    idioma = novo
    atualizar_botoes_idioma()
    print("Idioma:", idioma)


def atualizar_botoes_idioma():
    textos = {
        "pt": "Carregar .sb3",
        "en": "Load .sb3",
        "es": "Cargar .sb3"
    }

    botao_zip.configure(text=textos.get(idioma))

    if idioma == "pt":
        botao_br.configure(image=img_br_color)
        botao_en.configure(image=img_en_gray)
        botao_es.configure(image=img_es_gray)

    elif idioma == "en":
        botao_br.configure(image=img_br_gray)
        botao_en.configure(image=img_en_color)
        botao_es.configure(image=img_es_gray)

    elif idioma == "es":
        botao_br.configure(image=img_br_gray)
        botao_en.configure(image=img_en_gray)
        botao_es.configure(image=img_es_color)

# ===============================
# Funções dos botões
# ===============================
def mostrar_erro(msg):
    label_erro.configure(text=msg)

    # remove depois de 3 segundos (3000 ms)
    janela.after(3000, lambda: label_erro.configure(text=""))

def carregar_zip():
    global codigo_python

    try:
        arquivo_zip = filedialog.askopenfilename(
            title="Selecione um arquivo .sb3",
            filetypes=[("Arquivos Scratch", "*.sb3")]
        )

        if not arquivo_zip:
            return
        
        project = load_sb3(arquivo_zip)
        codigo_python = gerar_codigo_python(project)

        for i in range(101):
            barra_progresso.set(i/100)
            janela.update()
            time.sleep(0.01)
        
        gerar_assembly(codigo_python)
        
        print(f"Arquivo carregado: {arquivo_zip}")

        print("\nGERADO:\n")
        for linha in codigo_python:
            print(linha)

    except KeyError:
        if idioma == "pt":
            mostrar_erro("Código tem uma variável não definida")
        elif idioma == "en":
            mostrar_erro("The code contains an undefined variable")
        elif idioma == "es":
            mostrar_erro("El código contiene una variable sin definir")

    except Exception as e:
        # Captura qualquer outro erro e exibe na interface
        mostrar_erro(str(e))
        print(f"[ERRO]: {e}")  # Opcional: mantém o log no terminal

########## Seleção de modo
# ===============================
# Funções de seleção do processador
# ===============================

def selecionar_modo(novo):
    global modo
    modo = novo
    atualizar_botoes_modo()
    print("Modo:", modo)


def atualizar_botoes_modo():

    botoes = {
        "riscv": botao_riscv,
        "ramses": botao_ramses,
        "mips": botao_mips
    }

    for nome, botao in botoes.items():
        if modo == nome:
            botao.configure(
                fg_color="#E98512",
                text_color="white"
            )
        else:
            botao.configure(
                fg_color="black",
                text_color="white"
            )

################################################


# ===============================
# Frame central
# ===============================
frame_central = ctk.CTkFrame(janela, fg_color="transparent")
frame_central.pack(expand=True, fill="both")

# ===============================
# Fundo
# ===============================
imagem_original = Image.open(resource_path("images/plano_fundo.jpeg")).convert("RGBA")
alpha = 0.3
imagem_transparente = Image.blend(imagem_original, Image.new("RGBA", imagem_original.size), 1 - alpha)

bg_image_tk = ImageTk.PhotoImage(imagem_transparente)

label_fundo = ctk.CTkLabel(frame_central, image=bg_image_tk, text="")
label_fundo.place(relx=0.5, rely=0.5, anchor="center")

def atualizar_fundo(event):
    largura = event.width
    altura = event.height

    img = imagem_transparente.resize((largura, altura), Image.Resampling.LANCZOS)
    img_tk = ImageTk.PhotoImage(img)

    label_fundo.configure(image=img_tk)
    label_fundo.image = img_tk

frame_central.bind("<Configure>", atualizar_fundo)

# ===============================
# BARRA + BOTÃO
# ===============================
barra_progresso = ctk.CTkProgressBar(frame_central, width=400, progress_color="#19E912")
barra_progresso.place(relx=0.5, rely=0.4, anchor="center")
barra_progresso.set(0)

botao_zip = ctk.CTkButton(
    frame_central,
    text="Carregar .sb3",
    command=carregar_zip,
    fg_color="#E98512",       # cor do botão
    hover_color="#f7e714",    # cor ao passar o mouse
    text_color="black"          # cor do texto
)

botao_zip.place(relx=0.5, rely=0.5, anchor="center")

label_erro = ctk.CTkLabel(
    frame_central,
    text="",
    text_color="#ff4d4d",
    font=("Arial", 14)
)
label_erro.place(relx=0.5, rely=0.55, anchor="center")

# ===============================
# BOTÕES DE IDIOMA (TOPO DIREITO)
# ===============================

frame_topo = ctk.CTkFrame(frame_central, fg_color="transparent")
frame_topo.place(relx=1.0, rely=0.0, anchor="ne")

# ===============================
# BOTÕES DE SELEÇÃO DO PROCESSADOR
# ===============================

botao_riscv = ctk.CTkButton(
    frame_topo,
    text="RISC-V",
    width=65,
    height=28,
    corner_radius=0,
    fg_color="#E98512",
    hover_color="#C96F0A",
    text_color="white",
    command=lambda: selecionar_modo("riscv")
)
botao_riscv.pack(side="left", padx=3, pady=5)

botao_ramses = ctk.CTkButton(
    frame_topo,
    text="RAMSES",
    width=65,
    height=28,
    corner_radius=0,
    fg_color="black",
    hover_color="#333333",
    text_color="white",
    command=lambda: selecionar_modo("ramses")
)
botao_ramses.pack(side="left", padx=3, pady=5)

botao_mips = ctk.CTkButton(
    frame_topo,
    text="MIPS",
    width=65,
    height=28,
    corner_radius=0,
    fg_color="black",
    hover_color="#333333",
    text_color="white",
    command=lambda: selecionar_modo("mips")
)
botao_mips.pack(side="left", padx=3, pady=5)

# carregar imagens
img_br_color, img_br_gray = carregar_bandeira("images/br.png")
img_en_color, img_en_gray = carregar_bandeira("images/us.png")
img_es_color, img_es_gray = carregar_bandeira("images/esp.png")

botao_br = ctk.CTkButton(
    frame_topo, text="", image=img_br_color,
    width=40, fg_color="transparent", hover=False,
    command=lambda: selecionar_idioma("pt")
)
botao_br.pack(side="left", padx=5, pady=5)

botao_en = ctk.CTkButton(
    frame_topo, text="", image=img_en_gray,
    width=40, fg_color="transparent", hover=False,
    command=lambda: selecionar_idioma("en")
)
botao_en.pack(side="left", padx=5, pady=5)

botao_es = ctk.CTkButton(
    frame_topo, text="", image=img_es_gray,
    width=40, fg_color="transparent", hover=False,
    command=lambda: selecionar_idioma("es")
)
botao_es.pack(side="left", padx=5, pady=5)

# estado inicial
atualizar_botoes_idioma()
atualizar_botoes_modo()

def get_base_path():
    caminhos = [
        "C:\\ScratchV",
        os.path.join(os.getenv("LOCALAPPDATA", ""), "ScratchV"),
        os.path.join(os.path.expanduser("~"), "ScratchV")
    ]

    for caminho in caminhos:
        try:
            if caminho:
                os.makedirs(caminho, exist_ok=True)
                return caminho
        except PermissionError:
            continue

    if idioma == "pt":
        raise Exception("Não foi possível criar diretório em nenhum local.")
    elif idioma == "es":
        raise Exception("No se ha podido crear el directorio en ninguna ubicación.")
    elif idioma == "en":
        raise Exception("The directory could not be created in any location.")
    
def get_nome_arquivo():
    
    if modo == "riscv":
        nomes = {
            "pt": "codigo_gerado_riscv.asm",
            "en": "generated_code_riscv.asm",
            "es": "codigo_generado_riscv.asm"
        }
        return nomes.get(idioma, "codigo_gerado_riscv.asm")

    elif modo == "mips":
        nomes = {
            "pt": "codigo_gerado_mips.asm",
            "en": "generated_code_mips.asm",
            "es": "codigo_generado_mips.asm"
        }
        return nomes.get(idioma, "codigo_gerado_mips.asm")
    
    elif modo == "ramses":
        nomes = {
            "pt": "codigo_gerado_ramses.rad",
            "en": "generated_code_ramses.rad",
            "es": "codigo_generado_ramses.rad"
        }
        return nomes.get(idioma, "codigo_gerado_ramses.rad")

    else:
        nomes = {
            "pt": "codigo_gerado_.txt",
            "en": "generated_code.txt",
            "es": "codigo_generado.txt"
        }
        return nomes.get(idioma, "codigo_gerado.txt")
    
def gerar_assembly(codigo_python):

    reg = 0
    ultimo_reg = None
    registradores = {}
    label_id = 0
    stack_labels = []

    pasta_scratchv = get_base_path()
    os.makedirs(pasta_scratchv, exist_ok=True)

    nome_arquivo = get_nome_arquivo()
    caminho_arquivo = os.path.join(pasta_scratchv, nome_arquivo)

    with open(caminho_arquivo, "w", encoding="utf-8") as f:

        if modo == "riscv" or modo == "mips":
            f.write(".text\n")
            f.write(".globl main\n\n")
            f.write("main:\n")

        for linha in codigo_python:

            print(f"[DEBUG LINHA]: '{linha}'")
            
            linha = linha.strip()   # 🔥 CORRETO

            if not linha:
                continue

            # =========================
            # ATRIBUIÇÃO
            # =========================

            if linha.startswith("v="):
                partes = linha.split("=")
                var = partes[1].strip()

                # Verifica se há um valor imediato
                valor = None
                if len(partes) > 2 and partes[2].strip().isdigit():
                    valor = partes[2].strip()

                # Reutiliza registrador se a variável já existir
                if var in registradores:
                    reg_var = registradores[var]
                else:
                    reg_var = reg
                    registradores[var] = reg_var
                    reg += 1

                    if modo == "riscv" or modo == "mips":
                        if reg > 6:
                            if idioma == "pt":
                                raise Exception(f"Código Ultrapassou o Número de Variáveis Permitido")
                            elif idioma == "en":
                                raise Exception(f"Code Exceeded the Maximum Number of Variables")
                            elif idioma == "es":
                                raise Exception(f"El código ha superado el número máximo de variables permitido")
                            
                    elif modo == "ramses":
                        if reg > 2:
                            if idioma == "pt":
                                raise Exception(f"Código Ultrapassou o Número de Variáveis Permitido")
                            elif idioma == "en":
                                raise Exception(f"Code Exceeded the Maximum Number of Variables")
                            elif idioma == "es":
                                raise Exception(f"El código ha superado el número máximo de variables permitido")    
                ultimo_reg = reg_var
                
                # Geração do assembly
                if valor is not None:
                    if modo == "riscv":
                        if idioma == "pt":
                            f.write(f"   li t{reg_var}, {valor}                 "f"# Armazena o valor {valor} no registrador t{reg_var}\n\n")
                        elif idioma == "en":
                            f.write(f"   li t{reg_var}, {valor}                 "f"# Store the value {valor} in register t{reg_var}\n\n")
                        elif idioma == "es":
                            f.write(f"   li t{reg_var}, {valor}                 "f"# Almacena el valor {valor} en el registro t{reg_var}\n\n")
                    elif modo == "mips":
                        if idioma == "pt":
                            f.write(f"   li $t{reg_var}, {valor}                 "f"# Armazena o valor {valor} no registrador $t{reg_var}\n\n")
                        elif idioma == "en":
                            f.write(f"   li $t{reg_var}, {valor}                 "f"# Store the value {valor} in register $t{reg_var}\n\n")
                        elif idioma == "es":
                            f.write(f"   li $t{reg_var}, {valor}                 "f"# Almacena el valor {valor} en el registro $t{reg_var}\n\n")
                    elif modo == "ramses":
                        if reg_var == 0:
                            f.write("ORG 128\n\n")
                        f.write(f"   {var}:  DB  {valor}                 ; Armazena o valor {valor} na memoria\n\n")
            # =========================
            # SOMA
            # =========================
            elif linha.startswith("vr+"):
                conteudo = linha.split("=", 1)[1].strip()
                var_dest, op1, op2 = [p.strip() for p in conteudo.split("|")]

                if op1 not in registradores or op2 not in registradores:
                    if idioma == "pt":
                        raise Exception(f"Código tem uma Variável não definida")
                    elif idioma == "en":
                        raise Exception(f"The code contains an undefined variable")
                    elif idioma == "es":
                        raise Exception(f"El código contiene una variable sin definir")
                    
                r1 = registradores[op1]
                r2 = registradores[op2]

                # Reutiliza registrador do destino
                if var_dest in registradores:
                    reg_dest = registradores[var_dest]
                else:
                    reg_dest = reg
                    registradores[var_dest] = reg_dest
                    reg += 1

                    if reg > 6:
                        if idioma == "pt":
                            raise Exception(f"Código Ultrapassou o Número de Variáveis Permitido")
                        elif idioma == "en":
                            raise Exception(f"Code Exceeded the Maximum Number of Variables")
                        elif idioma == "es":
                            raise Exception(f"El código ha superado el número máximo de variables permitido")
                        
                print(f"Operando 1: {op1} -> t{registradores[op1]}")
                print(f"Operando 2: {op2} -> t{registradores[op2]}")

                if modo == "riscv":
                    if idioma == "pt":
                        f.write(f"   add t{reg_dest}, t{r1}, t{r2}              # Soma o valor armazenado em t{r1} com o armazenado em t{r2} e armazena o resultado no registrador t{reg_dest} \n\n")
                    elif idioma == "en":
                        f.write(f"   add t{reg_dest}, t{r1}, t{r2}              # Soma o valor armazenado em t{r1} com o armazenado em t{r2} e armazena o resultado no registrador t{reg_dest} \n\n")
                    elif idioma == "es":
                        f.write(f"   add t{reg_dest}, t{r1}, t{r2}              # Suma el valor almacenado en t{r1} con el almacenado en t{r2} y almacena el resultado en el registro t{reg_dest} \n\n")
                elif modo == "mips":
                    if idioma == "pt":
                        f.write(f"   add $t{reg_dest}, $t{r1}, $t{r2}         # Soma o valor armazenado em $t{r1} com o armazenado em $t{r2} e armazena o resultado no registrador $t{reg_dest} \n\n")
                    elif idioma == "en":
                        f.write(f"   add $t{reg_dest}, $t{r1}, $t{r2}         # Soma o valor armazenado em $t{r1} com o armazenado em $t{r2} e armazena o resultado no registrador $t{reg_dest} \n\n")
                    elif idioma == "es":
                        f.write(f"   add $t{reg_dest}, $t{r1}, $t{r2}         # Suma el valor almacenado en $t{r1} con el almacenado en $t{r2} y almacena el resultado en el registro $t{reg_dest} \n\n")
                elif modo == "ramses":
                    f.write("ORG 0\n\n")
                    f.write(f"   LDR A, {op1}              ; Carrega o valor de {op1} no Registrador A \n\n")
                    f.write(f"   ADD A, {op2}              ; Soma o valor de {op2} ao Registrador A \n\n")

                ultimo_reg = reg_dest
                
            # =========================
            # SUBTRAÇÃO
            # =========================
            elif linha.startswith("vr-"):
                print("DEBUG SUB:", linha)
                conteudo = linha.split("=", 1)[1].strip()

                # Caso 1: formato ideal → var_dest|var1|var2
                if "|" in conteudo:
                    partes = conteudo.split("|")

                    if len(partes) != 3:
                        if idioma == "pt":
                            raise Exception(f"Formato inválido para subtração")
                        elif idioma == "en":
                            raise Exception(f"Invalid format for subtraction")
                        elif idioma == "es":
                            raise Exception(f"Formato no válido para la resta")

                    var_dest = partes[0].strip()
                    op1 = partes[1].strip()
                    op2 = partes[2].strip()

                # Caso 2: formato tipo → soma=(var1-var2)
                elif "-" in conteudo:
                    var_dest, expr = conteudo.split("=", 1)
                    var_dest = var_dest.strip()

                    expr = expr.replace("(", "").replace(")", "")
                    op1, op2 = expr.split("-")

                    op1 = op1.strip()
                    op2 = op2.strip()

                else:
                    if idioma == "pt":
                        raise Exception(f"Formato inválido para subtração")
                    elif idioma == "en":
                        raise Exception(f"Invalid format for subtraction")
                    elif idioma == "es":
                        raise Exception(f"Formato no válido para la resta")


                # Validação das variáveis de origem
                if op1 not in registradores:
                    if idioma == "pt":
                        raise Exception(f"Código tem uma Variável não definida")
                    elif idioma == "en":
                        raise Exception(f"The code contains an undefined variable")
                    elif idioma == "es":
                        raise Exception(f"El código contiene una variable sin definir")
                                        
                if op2 not in registradores:
                    if idioma == "pt":   
                        raise Exception(f"Código tem uma Variável não definida")
                    elif idioma == "en":
                        raise Exception(f"The code contains an undefined variable")
                    elif idioma == "es":
                        raise Exception(f"El código contiene una variable sin definir")

                r1 = registradores[op1]
                r2 = registradores[op2]

                # 🔹 Reutiliza registrador da variável de destino, se existir
                if var_dest in registradores:
                    reg_dest = registradores[var_dest]
                else:
                    reg_dest = reg
                    registradores[var_dest] = reg_dest
                    reg += 1

                    if reg > 6:
                        if idioma == "pt":
                            raise Exception(f"Código Ultrapassou o Número de Variáveis Permitido")
                        elif idioma == "en":
                            raise Exception(f"Code Exceeded the Maximum Number of Variables")
                        elif idioma == "es":
                            raise Exception(f"El código ha superado el número máximo de variables permitido")
                        
                # Geração do assembly
                if idioma == "pt":
                    f.write(f"   sub t{reg_dest}, t{r1}, t{r2}              # Subtrai o valor armazenado em t{r1} do valor armazenado em t{r2} e armazena no registrador t{reg_dest} \n\n")
                elif idioma == "en":
                    f.write(f"   sub t{reg_dest}, t{r1}, t{r2}              # Subtrai o valor armazenado em t{r1} do valor armazenado em t{r2} e armazena no registrador t{reg_dest} \n\n")
                elif idioma == "es":
                    f.write(f"   sub t{reg_dest}, t{r1}, t{r2}              # Resta el valor almacenado en t{r1} del valor almacenado en t{r2} y lo almacena en el registro t{reg_dest} \n\n")

                ultimo_reg = reg_dest
            
            # =========================
            # PRINT
            # =========================
            elif linha.startswith("p="):

                var = linha.split("=")[1].strip()
                r = registradores[var]

                if modo == "riscv":
                    if idioma == "pt":
                        f.write("   li a7, 1             # Carrega o valor 1 no registrador a7, que define o codigo da syscall (servico do sistema), 1 = imprimir inteiro (print integer) \n")
                        f.write(f"   add a0, t{r}, zero    # Copia o valor do registrador t2 para a0, a0 é o registrador usado para passar o argumento da syscall, o inteiro que será impresso  \n") 
                        f.write("   ecall                # Executa uma chamada de sistema (environment call)\n\n")
                    elif idioma == "en":
                        f.write("   li a7, 1             # Loads the value 1 into register a7, which defines the syscall code (system service); 1 = print integer  \n")
                        f.write(f"   add a0, t{r}, zero    # Copies the value from register t2 to a0; a0 is the register used to pass the syscall argument, the integer that will be printed   \n") 
                        f.write("   ecall                # Performs an environment call\n\n")                    
                    elif idioma == "es":
                        f.write("   li a7, 1             # Carga el valor 1 en el registro a7, que define el código de la llamada al sistema (syscall), 1 = imprimir entero (print integer) \n")
                        f.write(f"   add a0, t{r}, zero    # Copia el valor del registro t2 a a0; a0 es el registro que se utiliza para pasar el argumento de la llamada al sistema, el entero que se imprimirá  \n") 
                        f.write("   ecall                # Ejecuta una llamada al sistema (environment call)\n\n")
                elif modo == "mips":
                    if idioma == "pt":
                        f.write("   li $v0, 1           # Carrega 1 em $v0, selecionando o serviço de impressão de inteiro \n")
                        f.write(f"   move $a0, $t{r}      # Copia o conteúdo de $t2 para $a0, argumento da syscall  \n") 
                        f.write("   syscall             # Executa a chamada de sistema (imprime o inteiro)\n\n")
                        f.write("   li $v0, 10          # Carrega 10 em $v0, selecionando o serviço de encerramento\n")
                        f.write("   syscall             # Executa a chamada de sistema (encerra o programa)\n\n")
                elif modo == "ramses":
                    f.write("   HLT                ; Encerra o programa\n\n")

            # =========================
            # IF IGUAL (BEQ)
            # =========================
            elif linha.startswith("i=="):
                conteudo = linha[len("i=="):].strip()
                var1, var2 = [v.strip() for v in conteudo.split("|")]

                if var1 not in registradores:
                    if idioma == "pt":   
                        raise Exception(f"Código tem uma Variável não definida")
                    elif idioma == "en":
                        raise Exception(f"The code contains an undefined variable")
                    elif idioma == "es":
                        raise Exception(f"El código contiene una variable sin definir")
                if var2 not in registradores:
                    if idioma == "pt":   
                        raise Exception(f"Código tem uma Variável não definida")
                    elif idioma == "en":
                        raise Exception(f"The code contains an undefined variable")
                    elif idioma == "es":
                        raise Exception(f"El código contiene una variable sin definir")

                r1 = registradores[var1]
                r2 = registradores[var2]

                if idioma == "pt":
                    label_true = f"SE_IGUAL_{label_id}"
                    label_else = f"SE_NAO_IGUAL_{label_id}"
                    label_end = f"FIM_SE_{label_id}"
                else:
                    label_true = f"IF_EQUAL_{label_id}"
                    label_else = f"IF_NOT_EQUAL_{label_id}"
                    label_end = f"IF_END_{label_id}"

                stack_labels.append({
                    "true": label_true,
                    "else": label_else,
                    "end": label_end,
                    "has_else": False
                })
                label_id += 1

                if idioma == "pt":
                    f.write(f"   beq t{r1}, t{r2}, {label_true}             # Compara os valores armazenados, se t{r1} = t{r2} pula para {label_true}, se nao continua \n")
                    f.write(f"   j {label_end}              # Salta para {label_end} se diferente \n\n")
                elif idioma == "en":
                    f.write(f"   beq t{r1}, t{r2}, {label_true}      # Compare the stored values, if t{r1} = t{r2} jump to {label_true}, if not, continue \n\n")
                    f.write(f"   j {label_end}             # Jump to {label_end} \n\n")
                elif idioma == "es":
                    f.write(f"   beq t{r1}, t{r2}, {label_true}      # Compara los valores almacenados; si t{r1} = t{r2}, salta a {label_true}; si no, continúa \n")
                    f.write(f"   j {label_end}             # Saltar a {label_end} si es diferente \n\n")
                        
            # =========================
            # IF MAIOR (BGT)
            # =========================
            elif linha.startswith("i>="):
                conteudo = linha[len("i>="):].strip()
                var1, var2 = [v.strip() for v in conteudo.split("|")]

                if var1 not in registradores:
                    if idioma == "pt":   
                        raise Exception(f"Código tem uma Variável não definida")
                    elif idioma == "en":
                        raise Exception(f"The code contains an undefined variable")
                    elif idioma == "es":
                        raise Exception(f"El código contiene una variable sin definir")
                if var2 not in registradores:
                    if idioma == "pt":   
                        raise Exception(f"Código tem uma Variável não definida")
                    elif idioma == "en":
                        raise Exception(f"The code contains an undefined variable")
                    elif idioma == "es":
                        raise Exception(f"El código contiene una variable sin definir")

                r1 = registradores[var1]
                r2 = registradores[var2]

                if idioma == "pt":
                    label_true = f"SE_MAIOR_{label_id}"
                    label_else = f"SE_NAO_MAIOR_{label_id}"
                    label_end = f"FIM_SE_{label_id}"
                else:
                    label_true = f"IF_GREATER_{label_id}"
                    label_else = f"IF_NOT_GREATER_{label_id}"
                    label_end = f"IF_END_{label_id}"

                stack_labels.append({
                    "true": label_true,
                    "else": label_else,
                    "end": label_end,
                    "has_else": False
                })
                label_id += 1

                # Se a condição for verdadeira, executa o bloco IF
                # Caso contrário, salta diretamente para o final
                if idioma == "pt":
                    f.write(f"   bgt t{r1}, t{r2}, {label_true}             # Se t{r1} > t{r2}, pula para {label_true}\n")
                    f.write(f"   j {label_end}              # Senao, pula para {label_end}\n\n")
                elif idioma == "en":
                    f.write(f"   bgt t{r1}, t{r2}, {label_true}      # If t{r1} > t{r2}, jump to {label_true}\n\n")
                    f.write(f"   j {label_end}             # Otherwise jump to {label_end}\n\n")
                elif idioma == "es":
                    f.write(f"   bgt t{r1}, t{r2}, {label_true}      # Si t{r1} > t{r2}, salta a {label_true}\n")
                    f.write(f"   j {label_end}             # Si no, salta a {label_end}\n\n")

            # =========================
            # IF MENOR (BLT)
            # =========================
            elif linha.startswith("i<="):
                conteudo = linha[len("i<="):].strip()
                var1, var2 = [v.strip() for v in conteudo.split("|")]

                if var1 not in registradores:
                    if idioma == "pt":   
                        raise Exception(f"Código tem uma Variável não definida")
                    elif idioma == "en":
                        raise Exception(f"The code contains an undefined variable")
                    elif idioma == "es":
                        raise Exception(f"El código contiene una variable sin definir")
                if var2 not in registradores:
                    if idioma == "pt":   
                        raise Exception(f"Código tem uma Variável não definida")
                    elif idioma == "en":
                        raise Exception(f"The code contains an undefined variable")
                    elif idioma == "es":
                        raise Exception(f"El código contiene una variable sin definir")

                r1 = registradores[var1]
                r2 = registradores[var2]

                if idioma == "pt":
                    label_true = f"SE_MENOR_{label_id}"
                    label_else = f"SE_NAO_MENOR_{label_id}"
                    label_end = f"FIM_SE_{label_id}"
                else:
                    label_true = f"IF_LESS_{label_id}"
                    label_else = f"IF_NOT_LESS_{label_id}"
                    label_end = f"IF_END_{label_id}"

                stack_labels.append({
                    "true": label_true,
                    "else": label_else,
                    "end": label_end,
                    "has_else": False
                })
                label_id += 1

                # a <= b  <=>  b >= a
                if idioma == "pt":
                    f.write(f"   blt t{r2}, t{r1}, {label_true}      #Se t{r1} < t{r2}, pula para {label_true} \n\n")
                    f.write(f"   j {label_end}      #Senao, pula para {label_end} \n\n")
                
                elif idioma == "en":
                    f.write(f"   blt t{r1}, t{r2}, {label_true}      # If t{r1} < t{r2}, jump to {label_true}\n\n")
                    f.write(f"   j {label_end}             # Otherwise jump to {label_end}\n\n")
               
                elif idioma == "es":
                    f.write(f"   blt t{r1}, t{r2}, {label_true}      #Si t{r1} < t{r2}, salta a {label_true} \n\n")
                    f.write(f"   j {label_end}             #Si no, salta a {label_end} \n\n")


            elif linha == "IF_START":
                if not stack_labels:
                    if idioma == "pt":
                        raise Exception("IF_START encontrado sem um IF correspondente.")
                    elif idioma == "en":
                        raise Exception("IF_START found without a corresponding IF.")
                    elif idioma == "es":
                        raise Exception("IF_START encontrado sin un IF correspondiente.")

                labels = stack_labels[-1]
                f.write(f"{labels['true']}:\n")

            elif linha == "ELSE_START":
                # O compilador RISC-V suporta apenas a estrutura IF...THEN.
                # Portanto, a presença de um bloco ELSE é considerada um erro.
                if idioma == "pt":
                    raise Exception(
                        "Bloco 'senão' não é suportado na geração de assembly RISC-V. "
                        "Utilize apenas a estrutura 'se ... então'."
                    )
                elif idioma == "en":
                    raise Exception(
                        "The 'else' block is not supported in RISC-V assembly generation. "
                        "Please use only the 'if ... then' structure."
                    )
                elif idioma == "es":
                    raise Exception(
                        "El bloque 'si no' no es compatible con la generación de código ensamblador RISC-V. "
                        "Utiliza únicamente la estructura 'si ... entonces'."
                    )

            elif linha == "IF_END":
                if not stack_labels:
                    if idioma == "pt":
                        raise Exception("IF_END encontrado sem um IF correspondente.")
                    elif idioma == "en":
                        raise Exception("IF_END found without a corresponding IF.")
                    elif idioma == "es":
                        raise Exception("IF_END encontrado sin un Si correspondiente.")

                labels = stack_labels.pop()
                f.write(f"{labels['end']}:\n\n")

            else:
                print("Linha não reconhecida:", linha)
    
    try:
        subprocess.Popen(f'explorer "{pasta_scratchv}"')
    except Exception as e:
        if idioma == "pt":
            raise Exception(f"Erro ao abrir pasta: {e}")
        elif idioma == "en":
            raise Exception(f"Error al abrir la carpeta: {e}")
        elif idioma == "es":
            raise Exception(f"Error opening folder: {e}")
        
# ===============================
# Executa
# ===============================
janela.mainloop()
