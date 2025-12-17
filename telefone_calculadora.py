import tkinter as tk
from tkinter import ttk
import random

def iniciar_telefone():
    # ==================================================
    # 1. JANELA PRINCIPAL
    # ==================================================
    root = tk.Tk()
    root.title("Número de Telefone")
    root.geometry("420x420")

    # Variável para armazenar o que o usuário digita no DDD
    ddd_salvo = ""

    # ==================================================
    # 2. TEXTOS (LABELS)
    # ==================================================
    ttk.Label(root, text="Qual é o seu número de telefone?").pack(pady=6)
    ttk.Label(root, text="Informe seu país").pack(pady=4)

    # ==================================================
    # 3. COMBOBOX (Dicionário de Países)
    # ==================================================
    # Chave é o nome, valor é o código internacional
    paises = {
        "Brasil": "+55",
        "Estados Unidos": "+1",
        "Portugal": "+351",
        "Argentina": "+54"
    }

    pais_selecionado = tk.StringVar()
    combo_pais = ttk.Combobox(
        root,
        values=list(paises.keys()),
        textvariable=pais_selecionado,
        state="readonly" # Impede o usuário de escrever no campo do país
    )
    combo_pais.pack()
    combo_pais.current(1) # Começa selecionado nos EUA por padrão

    # Label para mensagens de erro que aparecem em vermelho
    erro_label = ttk.Label(root, text="", foreground="red")
    erro_label.pack()

    # ==================================================
    # 4. ENTRY (Campo de Texto)
    # ==================================================
    # Usamos tk.Entry (em vez de ttk) para poder usar 'relief' e 'bd' (borda)
    e_local = tk.Entry(
        root,
        width=26,
        font=("Arial", 16),
        justify="center",
        bd=1,
        relief="solid"
    )
    e_local.pack(pady=15)

    # ==================================================
    # 5. LÓGICA DE GERAÇÃO (Funções Internas)
    # ==================================================
    
    # Gera 8 números aleatórios um por um e os junta
    def gerar_8_digitos():
        return "".join(str(random.randint(0, 9)) for _ in range(8))

    # Pega os números e coloca na "fôrma" com parênteses, código e hífen
    def montar_telefone(oito_digitos):
        pais = pais_selecionado.get()
        codigo = paises[pais]
        
        # Fatiamento: pega os 4 primeiros e os 4 últimos
        parte1 = oito_digitos[:4]
        parte2 = oito_digitos[4:]

        return f"{codigo} ({ddd_salvo}) 9 {parte1}-{parte2}"

    # Atualiza a caixa de texto e força o cursor para dentro do DDD
    def atualizar_entry(event=None):
        e_local.delete(0, tk.END)
        e_local.insert(0, montar_telefone(gerar_8_digitos()))
        erro_label.config(text="⚠️ Verifique seu DDD")

        # Move o cursor para logo após o primeiro parênteses
        texto = e_local.get()
        e_local.icursor(texto.index("(") + 1)

    # Faz o número mudar sempre que trocar o país no Combobox
    combo_pais.bind("<<ComboboxSelected>>", atualizar_entry)

    # ==================================================
    # 6. CONTROLE DE CLIQUE (Trava de UX)
    # ==================================================
    def controlar_clique(event):
        def corrigir():
            texto = e_local.get()
            inicio = texto.index("(") + 1
            fim = texto.index(")")
            pos = e_local.index(tk.INSERT) # Onde o usuário tentou clicar

            # Se clicar fora do espaço do DDD, joga o cursor de volta para lá
            if not (inicio <= pos <= fim):
                erro_label.config(text="❌ Clique inválido")
                e_local.icursor(inicio)

        # Executa a correção após o clique ser processado
        e_local.after_idle(corrigir)

    e_local.bind("<Button-1>", controlar_clique)

    # ==================================================
    # 7. CONTROLE DE TECLADO (Restrições Fortes)
    # ==================================================
    def controlar_teclado(event):
        nonlocal ddd_salvo # Altera a variável que está lá no topo

        texto = e_local.get()
        pos = e_local.index(tk.INSERT)
        inicio = texto.index("(") + 1
        fim = texto.index(")")

        # Bloqueia as setas do teclado para o usuário não "fugir" do DDD
        if event.keysym in ("Left", "Right", "Up", "Down"):
            erro_label.config(text="⛔ Setas bloqueadas")
            return "break"

        # Bloqueia qualquer digitação fora do parênteses
        if not (inicio <= pos <= fim):
            erro_label.config(text="⛔ Só edite o DDD")
            return "break"

        # Se não for número, bloqueia (impede letras e símbolos)
        if not event.char.isdigit():
            erro_label.config(text="❌ Apenas números")
            return "break"

        # Verifica o tamanho do DDD atual
        ddd_atual = texto[inicio:fim]

        # Trava em 2 dígitos
        if len(ddd_atual) >= 2:
            erro_label.config(text="⚠️ DDD muito longo")
            return "break"

        # Se for o segundo dígito sendo digitado, salva o DDD final
        if len(ddd_atual) == 1:
            ddd_salvo = ddd_atual + event.char
            erro_label.config(text="")

    e_local.bind("<Key>", controlar_teclado)

    # ==================================================
    # 8. PROCESSAMENTO DOS BOTÕES (Matemática)
    # ==================================================
    
    # Extrai apenas a parte numérica final do Entry para fazer contas
    def pegar_numero_final():
        texto = e_local.get()
        # Divide no '9 ' e pega a parte da direita, removendo o hífen
        numero_limpo = texto.split("9 ")[1].replace("-", "")
        return int(numero_limpo)

    # Recebe o resultado da conta, formata e coloca de volta na tela
    def atualizar_numero(valor):
        # zfill(8) garante que o número tenha sempre 8 dígitos (ex: 00012345)
        valor_str = str(abs(valor)).zfill(8)[:8]
        e_local.delete(0, tk.END)
        e_local.insert(0, montar_telefone(valor_str))
        erro_label.config(text="⚠️ Número não é verdadeiro")

    # ==================================================
    # 9. BOTÕES DE OPERAÇÃO
    # ==================================================
    frame = tk.Frame(root) # Container para os botões ficarem alinhados
    frame.pack(pady=10)

    # Botão dividir por 2
    ttk.Button(frame, text="/ 2",
        command=lambda: atualizar_numero(pegar_numero_final() // 2)
    ).grid(row=0, column=0, padx=5)

    # Botão multiplicar por 7
    ttk.Button(frame, text="x 7",
        command=lambda: atualizar_numero(pegar_numero_final() * 7)
    ).grid(row=0, column=1, padx=5)

    # Botão somar 15192
    ttk.Button(frame, text="+ 15192",
        command=lambda: atualizar_numero(pegar_numero_final() + 15192)
    ).grid(row=1, column=0, padx=5)

    # Botão subtrair 18965
    ttk.Button(frame, text="- 18965",
        command=lambda: atualizar_numero(pegar_numero_final() - 18965)
    ).grid(row=1, column=1, padx=5)

    # Botão de sorteio total (RANDOM)
    ttk.Button(frame, text="RANDOM",
        command=lambda: atualizar_numero(int(gerar_8_digitos()))
    ).grid(row=2, column=0, columnspan=2, pady=6)

    # Executa a geração inicial ao abrir
    atualizar_entry()
    
    # Mantém a janela aberta
    root.mainloop()

# Chama a função principal para rodar o app
iniciar_telefone()