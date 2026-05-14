"""
Sistema de Logica Fuzzy - Churrasqueira
Calcula o tempo de grelha para carne ao ponto.

Dependencias: pip install numpy matplotlib
"""

import numpy as np
import matplotlib.pyplot as plt


# ---------------------------------------------------------------------------
# Funcoes de pertinencia
# ---------------------------------------------------------------------------

class FuzzyMF:

    @staticmethod
    def trimf(x, a, b, c):
        """Triangular - escalar."""
        if x <= a or x >= c:
            return 0.0
        if x <= b:
            return (x - a) / (b - a)
        return (c - x) / (c - b)

    @staticmethod
    def trapmf(x, a, b, c, d):
        """Trapezoidal - escalar."""
        if x <= a or x >= d:
            return 0.0
        if b == a:
            esq = 1.0
        else:
            esq = (x - a) / (b - a)
        if d == c:
            dir_ = 1.0
        else:
            dir_ = (d - x) / (d - c)
        return min(max(esq, 0), 1, max(dir_, 0))

    @staticmethod
    def trimf_arr(u, a, b, c):
        """Triangular - array (para plotagem)."""
        return np.maximum(0, np.minimum(
            (u - a) / (b - a + 1e-10),
            (c - u) / (c - b + 1e-10)
        ))

    @staticmethod
    def trapmf_arr(u, a, b, c, d):
        """Trapezoidal - array (para plotagem)."""
        return np.maximum(0, np.minimum(
            np.minimum((u - a) / (b - a + 1e-10), 1.0),
            (d - u) / (d - c + 1e-10)
        ))


# ---------------------------------------------------------------------------
# Variaveis linguisticas
# ---------------------------------------------------------------------------

class Temperatura:
    universe = np.arange(0, 401, 1)

    def baixa(self, x):   return FuzzyMF.trapmf(x, 0, 0, 120, 160)
    def ideal(self, x):   return FuzzyMF.trimf(x, 150, 200, 250)
    def extrema(self, x): return FuzzyMF.trapmf(x, 230, 280, 400, 400)

    def baixa_arr(self):   return FuzzyMF.trapmf_arr(self.universe, 0, 0, 120, 160)
    def ideal_arr(self):   return FuzzyMF.trimf_arr(self.universe, 150, 200, 250)
    def extrema_arr(self): return FuzzyMF.trapmf_arr(self.universe, 230, 280, 400, 400)


class Espessura:
    universe = np.arange(0, 10.1, 0.1)

    def fina(self, x):   return FuzzyMF.trimf(x, 0, 0, 3)
    def media(self, x):  return FuzzyMF.trimf(x, 2, 4, 6)
    def grossa(self, x): return FuzzyMF.trimf(x, 5, 10, 10)

    def fina_arr(self):   return FuzzyMF.trimf_arr(self.universe, 0, 0, 3)
    def media_arr(self):  return FuzzyMF.trimf_arr(self.universe, 2, 4, 6)
    def grossa_arr(self): return FuzzyMF.trimf_arr(self.universe, 5, 10, 10)


class Tempo:
    universe = np.arange(0, 30.1, 0.1)   # minutos

    def pouco_arr(self): return FuzzyMF.trimf_arr(self.universe, 0,  4,  9)
    def medio_arr(self): return FuzzyMF.trimf_arr(self.universe, 7,  13, 19)
    def longo_arr(self): return FuzzyMF.trimf_arr(self.universe, 16, 23, 30)


# ---------------------------------------------------------------------------
# Motor de inferencia
# ---------------------------------------------------------------------------

class SistemaChurras:

    def __init__(self):
        self.temp     = Temperatura()
        self.esp      = Espessura()
        self.tempo    = Tempo()

    def calcular(self, temperatura, espessura):
        """
        Executa inferencia Mamdani e retorna (tempo_minutos, array_agregado).
        """
        t = self.temp
        e = self.esp
        u = self.tempo.universe

        # Fuzzificacao das entradas
        t_baixa   = t.baixa(temperatura)
        t_ideal   = t.ideal(temperatura)
        t_extrema = t.extrema(temperatura)

        e_fina   = e.fina(espessura)
        e_media  = e.media(espessura)
        e_grossa = e.grossa(espessura)

        pouco = self.tempo.pouco_arr()
        medio = self.tempo.medio_arr()
        longo = self.tempo.longo_arr()

        # Regras: SE (condicao) ENTAO (saida clipeada)
        # Logica: mais calor = menos tempo para o mesmo corte
        regras = [
            # Fogo fraco: sempre demora mais, independe da espessura
            np.minimum(min(t_baixa, e_fina),   medio),
            np.minimum(min(t_baixa, e_media),  longo),
            np.minimum(min(t_baixa, e_grossa), longo),

            # Fogo ideal: tempo proporcional a espessura
            np.minimum(min(t_ideal, e_fina),   pouco),
            np.minimum(min(t_ideal, e_media),  medio),
            np.minimum(min(t_ideal, e_grossa), longo),

            # Fogo extremo: reduz o tempo em todos os cortes
            np.minimum(min(t_extrema, e_fina),   pouco),
            np.minimum(min(t_extrema, e_media),  pouco),
            np.minimum(min(t_extrema, e_grossa), medio),
        ]

        # Agregacao (uniao por max)
        agregado = np.zeros_like(u)
        for r in regras:
            agregado = np.maximum(agregado, r)

        # Defuzzificacao por centroide
        total = np.sum(agregado)
        if total == 0:
            return 0.0, agregado

        resultado = round(float(np.sum(u * agregado) / total), 1)
        return resultado, agregado

    def status(self, tempo_min, temperatura):
        if temperatura < 160:
            return f"Fogo fraco. Aguarde o carvao esquentar. Tempo estimado: {tempo_min} min."
        if tempo_min < 9:
            return f"Temperatura alta. Sele por {tempo_min} min e acompanhe de perto."
        if tempo_min < 18:
            return f"Condicao ideal. Grelhe por {tempo_min} min para carne ao ponto."
        return f"Fogo fraco para o corte. Grelhe por {tempo_min} min com paciencia."


# ---------------------------------------------------------------------------
# Visualizacao
# ---------------------------------------------------------------------------

class Visualizador:

    def __init__(self, sistema):
        self.s = sistema

    def plotar(self, temperatura, espessura, tempo_resultado, agregado):
        fig, axes = plt.subplots(1, 3, figsize=(14, 4))
        fig.suptitle('Sistema Fuzzy - Churrasqueira', fontsize=13)

        s = self.s

        # Temperatura
        ax = axes[0]
        ax.plot(s.temp.universe, s.temp.baixa_arr(),   label='Baixa')
        ax.plot(s.temp.universe, s.temp.ideal_arr(),   label='Ideal')
        ax.plot(s.temp.universe, s.temp.extrema_arr(), label='Extrema')
        ax.axvline(temperatura, color='black', linestyle='--', label=f'{temperatura} graus C')
        ax.set_title('Temperatura (graus C)')
        ax.set_xlabel('Graus Celsius')
        ax.set_ylabel('Pertinencia')
        ax.legend()
        ax.set_ylim(-0.05, 1.1)

        # Espessura
        ax = axes[1]
        ax.plot(s.esp.universe, s.esp.fina_arr(),   label='Fina')
        ax.plot(s.esp.universe, s.esp.media_arr(),  label='Media')
        ax.plot(s.esp.universe, s.esp.grossa_arr(), label='Grossa')
        ax.axvline(espessura, color='black', linestyle='--', label=f'{espessura} cm')
        ax.set_title('Espessura (cm)')
        ax.set_xlabel('Centimetros')
        ax.legend()
        ax.set_ylim(-0.05, 1.1)

        # Tempo - saida com area agregada
        ax = axes[2]
        ax.plot(s.tempo.universe, s.tempo.pouco_arr(), label='Pouco')
        ax.plot(s.tempo.universe, s.tempo.medio_arr(), label='Medio')
        ax.plot(s.tempo.universe, s.tempo.longo_arr(), label='Longo')
        ax.fill_between(s.tempo.universe, agregado, alpha=0.3, color='gray', label='Area inferida')
        ax.axvline(tempo_resultado, color='black', linestyle='--', label=f'{tempo_resultado} min')
        ax.set_title('Tempo de Grelha (min)')
        ax.set_xlabel('Minutos')
        ax.legend()
        ax.set_ylim(-0.05, 1.1)

        plt.tight_layout()
        plt.savefig('grafico_fuzzy.png', dpi=150, bbox_inches='tight')
        print("Grafico salvo: grafico_fuzzy.png")
        plt.show()


# ---------------------------------------------------------------------------
# Execucao
# ---------------------------------------------------------------------------

if __name__ == '__main__':

    sistema = SistemaChurras()
    viz     = Visualizador(sistema)

    temperatura = 200   # graus C  <- altere aqui
    espessura   = 4     # cm       <- altere aqui

    tempo, agregado = sistema.calcular(temperatura, espessura)
    msg = sistema.status(tempo, temperatura)

    print(f"Temperatura : {temperatura} graus C")
    print(f"Espessura   : {espessura} cm")
    print(f"Tempo       : {tempo} minutos")
    print(f"Status      : {msg}")

    viz.plotar(temperatura, espessura, tempo, agregado)
