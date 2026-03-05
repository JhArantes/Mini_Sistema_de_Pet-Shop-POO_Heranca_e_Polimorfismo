# 🐾 Mini Sistema de Pet Shop — POO com Herança e Polimorfismo

> Projeto desenvolvido em Python utilizando os princípios de **Programação Orientada a Objetos**: herança, polimorfismo e encapsulamento.

---

## 📋 Objetivos do Sistema

- Cadastrar animais com nome, espécie e idade
- Registrar serviços realizados por animal
- Calcular o total gasto por animal (aplicando regras de desconto/acréscimo)
- Gerar relatório com contagem de serviços por tipo

---

## 🏗️ Arquitetura de Classes

```
Servico
│
Animal  ◄─────────────── classe base (instanciável diretamente)
├── Gato(Animal)         vacina com 10% de desconto
└── Cachorro(Animal)     banho com 20% de acréscimo

Petshop                  fachada/controlador
```

### Diagrama de Herança

```
        ┌──────────────┐
        │    Animal    │  ← classe base
        │  nome        │     instanciada diretamente
        │  idade       │     para Pipoca (coelho)
        │  especie     │
        │  historico[] │
        └──────┬───────┘
               │ herda
       ┌───────┴────────┐
       ▼                ▼
  ┌─────────┐     ┌──────────┐
  │  Gato   │     │ Cachorro │
  │ vacina  │     │  banho   │
  │  −10%   │     │  +20%    │
  └─────────┘     └──────────┘
```

---

## 📦 Estrutura do Código

### Classe `Servico`

Representa um serviço com **preço base** e **preço final** (após ajuste).

```python
class Servico:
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
        if not self.tem_ajuste:
            return f"R$ {self._preco_final:.2f}"
        variacao = self._preco_final - self._preco_base
        sinal = "+" if variacao > 0 else "-"
        pct = abs((variacao / self._preco_base) * 100)
        return (
            f"R$ {self._preco_final:.2f} "
            f"({sinal}{pct:.0f}% sobre R$ {self._preco_base:.2f})"
        )
```

---

### Classe `Animal` (Base)

Classe **concreta** que pode ser instanciada diretamente para animais sem regras especiais. Define o método `calcular_preco_servico()` que as subclasses sobrescrevem via **polimorfismo**.

```python
class Animal:
    def __init__(self, nome: str, idade: int, especie: str = "animal") -> None:
        self._nome = nome
        self._idade = idade
        self._especie = especie
        self._historico: list[Servico] = []

    def calcular_preco_servico(self, tipo: str) -> float:
        """Preço sem ajuste — comportamento padrão da classe base."""
        return Servico.CATALOGO[tipo]

    def adicionar_servico(self, tipo: str) -> Servico:
        preco_final = self.calcular_preco_servico(tipo)
        servico = Servico(tipo, preco_final)
        self._historico.append(servico)
        return servico

    def calcular_total(self) -> float:
        return sum(s.preco for s in self._historico)
```

---

### Classe `Gato` — Herança + Polimorfismo

Sobrescreve `calcular_preco_servico` para aplicar **−10% na vacina**.

```python
class Gato(Animal):
    def __init__(self, nome: str, idade: int) -> None:
        super().__init__(nome, idade, especie="gato")

    def calcular_preco_servico(self, tipo: str) -> float:
        preco = super().calcular_preco_servico(tipo)
        if tipo == "vacina":
            return preco * 0.90   # -10%
        return preco
```

---

### Classe `Cachorro` — Herança + Polimorfismo

Sobrescreve `calcular_preco_servico` para aplicar **+20% no banho**.

```python
class Cachorro(Animal):
    def __init__(self, nome: str, idade: int) -> None:
        super().__init__(nome, idade, especie="cachorro")

    def calcular_preco_servico(self, tipo: str) -> float:
        preco = super().calcular_preco_servico(tipo)
        if tipo == "banho":
            return preco * 1.20   # +20%
        return preco
```

---

### Classe `Petshop` (Controlador / Fachada)

Centraliza o cadastro de animais e o registro de serviços. Delega o cálculo de preço ao próprio animal — o `Petshop` não precisa saber as regras de cada espécie.

```python
class Petshop:
    def __init__(self, nome_estabelecimento: str = "Meu Petshop") -> None:
        self._nome = nome_estabelecimento
        self._animais: dict[str, Animal] = {}

    def cadastrar_animal(self, animal: Animal) -> None:
        chave = animal.nome.lower()
        if chave in self._animais:
            raise ValueError(f"Animal '{animal.nome}' já cadastrado.")
        self._animais[chave] = animal

    def registrar_servico(self, nome_animal: str, tipo_servico: str) -> None:
        animal = self.buscar_animal(nome_animal)
        if animal is None:
            raise LookupError(f"Animal '{nome_animal}' não encontrado.")
        # Polimorfismo: cada animal aplica suas próprias regras de preço
        servico = animal.adicionar_servico(tipo_servico)

    def relatorio_total_por_animal(self) -> None:
        for animal in self._animais.values():
            total = animal.calcular_total()
            # ... impressão formatada

    def relatorio_contagem_servicos(self) -> None:
        contagem: dict[str, int] = {tipo: 0 for tipo in Servico.CATALOGO}
        for animal in self._animais.values():
            for servico in animal.listar_servicos():
                contagem[servico.tipo] += 1
        # ... impressão formatada
```

---

## 🐶🐱🐰 Animais Cadastrados

| Nome   | Espécie  | Idade | Classe usada              |
|--------|----------|-------|---------------------------|
| Luna   | Gato     | 3 anos | `Gato(Animal)`           |
| Rex    | Cachorro | 5 anos | `Cachorro(Animal)`       |
| Pipoca | Coelho   | 2 anos | `Animal` (diretamente)   |

---

## 💰 Tabela de Preços e Regras

| Serviço | Preço Base | Gato        | Cachorro    | Outros |
|---------|-----------|-------------|-------------|--------|
| Banho   | R$ 60,00  | R$ 60,00    | **R$ 72,00** (+20%) | R$ 60,00 |
| Tosa    | R$ 80,00  | R$ 80,00    | R$ 80,00    | R$ 80,00 |
| Vacina  | R$ 120,00 | **R$ 108,00** (−10%) | R$ 120,00 | R$ 120,00 |

---

## 🧾 Serviços Registrados

| Animal | Serviços         |
|--------|------------------|
| Luna   | Banho, Vacina    |
| Rex    | Banho, Tosa      |
| Pipoca | Vacina           |

---

## 📊 Saída do Sistema

```
══════════════════════════════════════════════════
               PETSHOP FELIZ ANIMAL             
══════════════════════════════════════════════════

[ CADASTRO DE ANIMAIS ]
✔ Animal cadastrado: Luna (gato, 3 anos)
✔ Animal cadastrado: Rex (cachorro, 5 anos)
✔ Animal cadastrado: Pipoca (coelho, 2 anos)

[ REGISTRO DE SERVIÇOS ]
  → Banho   para Luna      R$ 60.00
  → Vacina  para Luna      R$ 108.00 (-10% sobre R$ 120.00)
  → Banho   para Rex       R$ 72.00 (+20% sobre R$ 60.00)
  → Tosa    para Rex       R$ 80.00
  → Vacina  para Pipoca    R$ 120.00

══════════════════════════════════════════════════
              TOTAL GASTO POR ANIMAL            
══════════════════════════════════════════════════
  Luna     (gato    )
    Serviços: banho=R$ 60.00 | vacina=R$ 108.00 (-10% sobre R$ 120.00)
        TOTAL: R$ 168.00

  Rex      (cachorro)
    Serviços: banho=R$ 72.00 (+20% sobre R$ 60.00) | tosa=R$ 80.00
        TOTAL: R$ 152.00

  Pipoca   (coelho  )
    Serviços: vacina=R$ 120.00
        TOTAL: R$ 120.00

══════════════════════════════════════════════════

══════════════════════════════════════════════════
               CONTAGEM DE SERVIÇOS             
══════════════════════════════════════════════════
  Banho   : 2x  ██
  Tosa    : 1x  █
  Vacina  : 2x  ██
══════════════════════════════════════════════════
```

---

## ✅ Conceitos de POO Aplicados

| Conceito          | Onde foi aplicado                                                                 |
|-------------------|-----------------------------------------------------------------------------------|
| **Herança**       | `Gato` e `Cachorro` herdam de `Animal`                                            |
| **Polimorfismo**  | `calcular_preco_servico()` é sobrescrito em cada subclasse com regras próprias    |
| **Encapsulamento**| Atributos privados com `_` e acesso via `@property`                               |
| **Abstração**     | `Petshop` não precisa conhecer as regras de preço de cada animal                  |

---

## ▶️ Como Executar

```bash
python petshop.py
```

> Requer **Python 3.10+** (uso de `float | None` na tipagem).
