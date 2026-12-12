# Curso de Python

O [Curso de Python](https://brunocampos01.github.io/curso-de-python/) é gratuito e open source, em português, para quem está começando. Cada aula tem exemplos, saídas salvas e um botão para abrir no Google Colab.

Feito por [brunocampos01](https://linkedin.com/in/brunocampos01/).

> **English:** A free, open-source Python course for beginners. Start with [Basics in English](https://brunocampos01.github.io/curso-de-python/en/).
>
> **Español:** Explora la [vista previa en español](https://brunocampos01.github.io/curso-de-python/es/). Las lecciones sin traducir se muestran en portugués con un aviso.
> [Buscamos a alguien que revise la traducción al español latinoamericano](https://github.com/brunocampos01/curso-de-python/issues/24), empezando por el módulo Básico.

## Prévia do curso

[![Aula de print e comentários com código, saída e botão para abrir no Colab](docs/images/aula-print-e-comentarios.webp)](https://brunocampos01.github.io/curso-de-python/01-basico/01-introducao/02-print-e-comentarios/)

[![Aula sobre o padrão Strategy com diagrama de classes](docs/images/aula-padrao-strategy.webp)](https://brunocampos01.github.io/curso-de-python/04-padroes-de-projeto/04-comportamentais/strategy/01-strategy/)

## Módulos

| Módulo | O que você aprende | Aulas |
|---|---|---|
| [Básico](course/pt-BR/01-basico) | introdução, estruturas de decisão e laços, listas, funções, strings, arquivos, dicionários, exceções e conjuntos | 73 |
| [Avançado](course/pt-BR/02-avancado) | `del` e `is`, módulos, decoradores, armazenamento de dados, iteradores, testes, ferramentas de sistema, execução paralela e internet | 45 |
| [Orientação a Objeto](course/pt-BR/03-orientacao-a-objeto) | classes, associação, herança, encapsulamento, classes abstratas, sobrecarga de operadores, mixins, metaclasses e descritores | 18 |
| [Padrões de Projeto](course/pt-BR/04-padroes-de-projeto) | padrões criacionais, estruturais e comportamentais, cada um com teoria e exemplos | 94 |
| [Estruturas de Dados](course/pt-BR/05-estruturas-de-dados) | listas encadeadas, filas, deques, pilhas, árvores binárias de busca, matrizes e NumPy | 16 |

## Como estudar

Os notebooks abrem direto no GitHub, com as saídas já salvas. Para rodar o código no seu computador, instale o Python 3.13 e o Jupyter:

```bash
pip install notebook
jupyter notebook
```

Algumas aulas usam pacotes extras, como `pytest` e `numpy`.

## Contribuir

Achou um erro? Abra uma [issue](https://github.com/brunocampos01/curso-de-python/issues) ou mande um pull request com a correção. Para propor uma aula nova, abra uma issue antes.

Faça perguntas na [área de dúvidas](https://github.com/brunocampos01/curso-de-python/discussions/categories/q-a).

Conheça também os [projetos acadêmicos](https://brunocampos01.github.io/curso-de-python/#course-academic-title), com aulas, exercícios e trabalhos universitários.

Leia o [guia de contribuição](CONTRIBUTING.md), o [Código de Conduta](CODE_OF_CONDUCT.md), o [glossário](GLOSSARY.md) e as [decisões de arquitetura](docs/adr).

## Licença

- O texto das aulas está sob a licença [CC BY-SA 4.0](LICENSE).
- O código (as células de código dos notebooks e os arquivos `.py`) está sob a licença [MIT](LICENSE-CODE).

Este curso começou como uma pasta do repositório [understanding-the-python-ecosystem](https://github.com/brunocampos01/understanding-the-python-ecosystem), e o histórico dos commits veio junto.
