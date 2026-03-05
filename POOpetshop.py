from typing import Optional


# ─────────────────────────────────────────────
#  CAMADA DE SERVIÇOS
# ─────────────────────────────────────────────

class Servico:
    """Representa um serviço com preço base e preço final (após ajuste)."""

    CATALOGO: dict[str, float] = {
        "banho": 60.0,
        "tosa": 80.0,
        "vacina": 120.0,
    }

    def __init__(self, tipo: str, preco_final: float | None = None) -> None:
        tipo = tipo.lower().strip()
        if tipo not in self.CATALOGO:
            raise ValueError(
                f"Serviço '{tipo}' inválido. "
                f"Opções: {', '.join(self.CATALOGO)}"
            )
        self._tipo = tipo
        self._preco_base = self.CATALOGO[tipo]
        self._preco_final = preco_final if preco_final is not None else self._preco_base

    @property
    def tipo(self) -> str:
        return self._tipo

    @property
    def preco_base(self) -> float:
        return self._preco_base

    @property
    def preco(self) -> float:
        return self._preco_final

    @property
    def tem_ajuste(self) -> bool:
        return round(self._preco_final, 2) != round(self._preco_base, 2)

    def descricao_preco(self) -> str:
        """Retorna descrição legível do preço, indicando ajuste se houver."""
        if not self.tem_ajuste:
            return f"R$ {self._preco_final:.2f}"
        variacao = self._preco_final - self._preco_base
        sinal = "+" if variacao > 0 else "-"
        pct = abs((variacao / self._preco_base) * 100)
        return (
            f"R$ {self._preco_final:.2f} "
            f"({sinal}{pct:.0f}% sobre R$ {self._preco_base:.2f})"
        )

    def __repr__(self) -> str:
        return f"Servico(tipo={self._tipo!r}, preco={self.descricao_preco()})"


# ─────────────────────────────────────────────
#  CAMADA DE ANIMAIS  (Herança + Polimorfismo)
# ─────────────────────────────────────────────

class Animal:
    """
    Classe base para todos os animais.
    Pode ser instanciada diretamente para espécies sem regras especiais.
    Subclasses sobrescrevem `calcular_preco_servico` para aplicar
    descontos ou acréscimos específicos.
    """

    def __init__(self, nome: str, idade: int, especie: str = "animal") -> None:
        self._nome = nome
        self._idade = idade
        self._especie = especie
        self._historico: list[Servico] = []

    # ── propriedades ──────────────────────────
    @property
    def nome(self) -> str:
        return self._nome

    @property
    def idade(self) -> int:
        return self._idade

    @property
    def especie(self) -> str:
        return self._especie

    # ── regra de preço (POLIMORFISMO) ─────────
    def calcular_preco_servico(self, tipo: str) -> float:
        """Preço sem ajuste — comportamento padrão da classe base."""
        return Servico.CATALOGO[tipo]

    # ── comportamentos ────────────────────────
    def adicionar_servico(self, tipo: str) -> Servico:
        preco_final = self.calcular_preco_servico(tipo)
        servico = Servico(tipo, preco_final)
        self._historico.append(servico)
        return servico

    def calcular_total(self) -> float:
        return sum(s.preco for s in self._historico)

    def listar_servicos(self) -> list[Servico]:
        return list(self._historico)

    def __repr__(self) -> str:
        return (
            f"{self.__class__.__name__}("
            f"nome={self._nome!r}, idade={self._idade}, "
            f"especie={self._especie!r})"
        )


class Gato(Animal):
    """
    Gato herda de Animal.
    Regra especial: vacina com 10% de DESCONTO.
    """

    def __init__(self, nome: str, idade: int) -> None:
        super().__init__(nome, idade, especie="gato")

    def calcular_preco_servico(self, tipo: str) -> float:
        preco = super().calcular_preco_servico(tipo)
        if tipo == "vacina":
            return preco * 0.90   # -10 %
        return preco


class Cachorro(Animal):
    """
    Cachorro herda de Animal.
    Regra especial: banho com 20% de ACRÉSCIMO.
    """

    def __init__(self, nome: str, idade: int) -> None:
        super().__init__(nome, idade, especie="cachorro")

    def calcular_preco_servico(self, tipo: str) -> float:
        preco = super().calcular_preco_servico(tipo)
        if tipo == "banho":
            return preco * 1.20   # +20 %
        return preco


# ─────────────────────────────────────────────
#  CAMADA DO PETSHOP  (Fachada / Controlador)
# ─────────────────────────────────────────────

class Petshop:
    """Gerencia o cadastro de animais e registro de serviços."""

    def __init__(self, nome_estabelecimento: str = "Meu Petshop") -> None:
        self._nome = nome_estabelecimento
        self._animais: dict[str, Animal] = {}   # chave: nome do animal

    # ── cadastro ──────────────────────────────
    def cadastrar_animal(self, animal: Animal) -> None:
        chave = animal.nome.lower()
        if chave in self._animais:
            raise ValueError(f"Animal '{animal.nome}' já cadastrado.")
        self._animais[chave] = animal
        print(f"✔ Animal cadastrado: {animal.nome} ({animal.especie}, {animal.idade} anos)")

    def buscar_animal(self, nome: str) -> Optional[Animal]:
        return self._animais.get(nome.lower())

    # ── serviços ──────────────────────────────
    def registrar_servico(self, nome_animal: str, tipo_servico: str) -> None:
        animal = self.buscar_animal(nome_animal)
        if animal is None:
            raise LookupError(f"Animal '{nome_animal}' não encontrado.")
        # O próprio animal calcula o preço com suas regras (polimorfismo)
        servico = animal.adicionar_servico(tipo_servico)
        print(
            f"  → {tipo_servico.capitalize():<7} para {animal.nome:<8}  "
            f"{servico.descricao_preco()}"
        )

    # ── relatórios ────────────────────────────
    def relatorio_total_por_animal(self) -> None:
        print("\n" + "═" * 50)
        print(f"  {'TOTAL GASTO POR ANIMAL':^46}")
        print("═" * 50)
        for animal in self._animais.values():
            total = animal.calcular_total()
            detalhes = " | ".join(
                f"{s.tipo}={s.descricao_preco()}"
                for s in animal.listar_servicos()
            ) or "nenhum"
            print(f"  {animal.nome:<8} ({animal.especie:<8})")
            print(f"    Serviços: {detalhes}")
            print(f"    {'TOTAL:':>10} R$ {total:.2f}")
            print()
        print("═" * 50)

    def relatorio_contagem_servicos(self) -> None:
        contagem: dict[str, int] = {tipo: 0 for tipo in Servico.CATALOGO}
        for animal in self._animais.values():
            for servico in animal.listar_servicos():
                contagem[servico.tipo] += 1

        print("\n" + "═" * 50)
        print(f"  {'CONTAGEM DE SERVIÇOS':^46}")
        print("═" * 50)
        for tipo, qtd in contagem.items():
            barra = "█" * qtd
            print(f"  {tipo.capitalize():<8}: {qtd}x  {barra}")
        print("═" * 50)


# ─────────────────────────────────────────────
#  EXECUÇÃO PRINCIPAL
# ─────────────────────────────────────────────

def main() -> None:
    loja = Petshop("PetShop Feliz Animal")

    print(f"\n{'═'*50}")
    print(f"  {loja._nome.upper():^46}")
    print(f"{'═'*50}\n")

    # ── Cadastro de animais ───────────────────
    print("[ CADASTRO DE ANIMAIS ]")
    loja.cadastrar_animal(Gato("Luna", 3))
    loja.cadastrar_animal(Cachorro("Rex", 5))
    loja.cadastrar_animal(Animal("Pipoca", 2, especie="coelho"))  # sem subclasse → preço normal

    # ── Registro de serviços ──────────────────
    print("\n[ REGISTRO DE SERVIÇOS ]")
    loja.registrar_servico("Luna", "banho")
    loja.registrar_servico("Luna", "vacina")

    loja.registrar_servico("Rex", "banho")
    loja.registrar_servico("Rex", "tosa")

    loja.registrar_servico("Pipoca", "vacina")

    # ── Relatórios ────────────────────────────
    loja.relatorio_total_por_animal()
    loja.relatorio_contagem_servicos()


if __name__ == "__main__":
    main()
