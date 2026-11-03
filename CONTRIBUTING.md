# Guia de Contribuição — Fake ID

Obrigado pelo interesse em contribuir com o **Fake ID**! Este é um projeto acadêmico de código aberto voltado ao estudo de desenvolvimento de jogos em Python com Pygame-CE.

---

## Como começar

1. **Faça um Fork e Clone:**
   ```bash
   git clone https://github.com/SEU-USUARIO/Fake-id.git
   cd Fake-id
   ```

2. **Crie e ative o ambiente virtual:**
   ```bash
   python -m venv .venv
   # Windows:
   .venv\Scripts\activate
   # Linux / macOS:
   source .venv/bin/activate
   ```

3. **Instale as dependências:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Verifique se todos os testes estão passando:**
   ```bash
   python -m unittest discover -s tests -p "test_*.py"
   ```

---

## Diretrizes de Desenvolvimento

Para manter a consistência e a integridade da arquitetura do jogo, siga estas regras fundamentais:

- **Resolução e Escala:** O jogo roda com resolução lógica fixa de 640x360 pixels (proporção 16:9) e escala em múltiplos inteiros para manter pixel art nítido.
- **Separação de Dados e Lógica:** Todas as definições de fases devem residir exclusivamente nos arquivos declarativos `levels/level_XX.py`, sem implementação de mecânicas ou lógica nesses arquivos.
- **Taxa de Quadros:** O loop principal deve sempre operar a 60 FPS com suporte a delta-time.
- **Salvamento Atômico:** Qualquer modificação na persistência do jogador em `save.py` deve manter salvamentos atômicos e proteção contra corrupção de arquivos.
- **Cobertura de Testes:** Todo novo recurso ou correção de bug deve vir acompanhado de testes unitários na pasta `tests/`.

---

## Enviando suas alterações

1. Crie uma branch para a sua funcionalidade:
   ```bash
   git checkout -b feature/minha-melhoria
   ```
2. Realize commits atômicos com mensagens no padrão Conventional Commits (ex.: `feat: adicionar suporte a vibração`, `fix: corrigir colisão`).
3. Execute a suíte de testes completa antes de abrir o Pull Request:
   ```bash
   python -m unittest discover -s tests -p "test_*.py"
   python tests/smoke_test.py --max-fase 11
   ```
4. Abra um Pull Request detalhando o problema resolvido ou a melhoria implementada.
