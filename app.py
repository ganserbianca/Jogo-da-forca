from flask import Flask, render_template, request, redirect, url_for, session

app = Flask(__name__)
app.secret_key = "troque-por-uma-chave-secreta"

MAX_TENTATIVAS = 6


def novo_jogo(palavra):
    session["palavra"] = palavra.strip().upper()
    session["certas"] = []
    session["erradas"] = []
    session["tentativas"] = MAX_TENTATIVAS
    session["resultado"] = None
    session["mensagem"] = "Partida iniciada! Escolha uma letra."
    session["tipo_mensagem"] = "aviso"


@app.route("/")
def index():
    if "palavra" not in session:
        return render_template("index.html", iniciou=False)

    palavra = session["palavra"]
    exibida = [letra if letra == " " or letra in session["certas"] else "_" for letra in palavra]

    return render_template(
        "index.html",
        iniciou=True,
        palavra=exibida,
        erradas=session["erradas"],
        tentativas=session["tentativas"],
        max_tentativas=MAX_TENTATIVAS,
        resultado=session["resultado"],
        resposta=palavra if session["resultado"] == "Derrota" else None,
        erros=len(session["erradas"]),
        mensagem=session.get("mensagem", ""),
        tipo_mensagem=session.get("tipo_mensagem", "aviso")
    )


@app.route("/iniciar", methods=["POST"])
def iniciar():
    palavra = request.form.get("palavra", "").strip()

    if palavra and all(letra.isalpha() or letra.isspace() for letra in palavra):
        novo_jogo(palavra)
    else:
        session.clear()
        session["erro_inicio"] = "Digite uma palavra usando apenas letras e espaços."

    return redirect(url_for("index"))


@app.route("/adivinhar", methods=["POST"])
def adivinhar():
    if "palavra" not in session or session["resultado"] is not None:
        return redirect(url_for("index"))

    letra = request.form.get("letra", "").strip().upper()

    if len(letra) != 1 or not letra.isalpha():
        session["mensagem"] = "Digite apenas uma letra."
        session["tipo_mensagem"] = "erro"
    elif letra in session["certas"] or letra in session["erradas"]:
        session["mensagem"] = f"Você já tentou a letra {letra}. Escolha outra!"
        session["tipo_mensagem"] = "aviso"
    elif letra in session["palavra"]:
        session["certas"].append(letra)
        session["mensagem"] = f"Boa! A letra {letra} existe na palavra."
        session["tipo_mensagem"] = "sucesso"
    else:
        session["erradas"].append(letra)
        session["tentativas"] -= 1
        session["mensagem"] = f"A letra {letra} não está na palavra. Tente outra!"
        session["tipo_mensagem"] = "erro"

    if all(letra == " " or letra in session["certas"] for letra in session["palavra"]):
        session["resultado"] = "Vitoria"
        session["mensagem"] = "Parabéns! Você descobriu a palavra!"
        session["tipo_mensagem"] = "sucesso"
    elif session["tentativas"] == 0:
        session["resultado"] = "Derrota"
        session["mensagem"] = "Suas tentativas acabaram!"
        session["tipo_mensagem"] = "erro"

    return redirect(url_for("index"))


@app.route("/reiniciar")
def reiniciar():
    session.clear()
    return redirect(url_for("index"))


@app.route("/regras")
def regras():
    return render_template("regras.html")


if __name__ == "__main__":
    app.run(debug=True)
