# Contributing to English to Arabic Conversational AI

Thank you for your interest in contributing! This document provides guidelines and instructions for contributing to this project.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [How to Contribute](#how-to-contribute)
- [Development Setup](#development-setup)
- [Coding Standards](#coding-standards)
- [Testing](#testing)
- [Pull Request Process](#pull-request-process)
- [Reporting Bugs](#reporting-bugs)
- [Suggesting Features](#suggesting-features)

---

## Code of Conduct

By participating in this project, you agree to:

- Be respectful and inclusive
- Accept constructive criticism gracefully
- Focus on what's best for the community
- Show empathy towards other contributors

---

## Getting Started

1. **Fork the repository** on GitHub
2. **Clone your fork** locally:
   ```bash
   git clone https://github.com/YOUR_USERNAME/english-to-arabic-convo.git
   cd english-to-arabic-convo
   ```
3. **Add upstream remote**:
   ```bash
   git remote add upstream https://github.com/Kandil7/english-to-arabic-convo.git
   ```
4. **Create a branch** for your changes:
   ```bash
   git checkout -b feature/your-feature-name
   ```

---

## How to Contribute

### Types of Contributions

We welcome various types of contributions:

- **Bug fixes** - Fix issues and improve stability
- **New features** - Add new functionality
- **Documentation** - Improve README, docstrings, or add tutorials
- **Tests** - Add or improve test coverage
- **Performance** - Optimize code for speed or memory
- **Refactoring** - Improve code quality without changing behavior

---

## Development Setup

1. **Create a virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Install development dependencies**:
   ```bash
   pip install pytest pytest-cov black flake8 mypy
   ```

4. **Verify installation**:
   ```bash
   python -c "import torch; import transformers; import gradio; print('All imports successful')"
   ```

---

## Coding Standards

### Python Style Guide

- Follow [PEP 8](https://pep8.org/) style guidelines
- Use **4 spaces** for indentation (no tabs)
- Maximum line length: **100 characters**
- Use descriptive variable names

### Code Formatting

Format your code with **Black**:
```bash
black src/
```

Check code style with **Flake8**:
```bash
flake8 src/ --max-line-length=100
```

### Type Hints

Use type hints for function parameters and return values:

```python
def translate(text: str, max_length: int = 512) -> str:
    """Translate text to Arabic."""
    pass
```

Check types with **mypy**:
```bash
mypy src/
```

### Documentation

- Add docstrings to all classes and functions
- Use Google-style docstrings:

```python
def example_function(param1: str, param2: int) -> bool:
    """
    Brief description of the function.

    Args:
        param1: Description of param1
        param2: Description of param2

    Returns:
        Description of return value

    Raises:
        ValueError: When param2 is negative
    """
    pass
```

### Error Handling

- Always validate inputs
- Provide descriptive error messages
- Log errors appropriately
- Use custom exceptions when appropriate

```python
def validate_audio(path: str):
    if not path:
        raise ValueError("Audio path cannot be empty")

    if not os.path.exists(path):
        raise FileNotFoundError(f"Audio file not found: {path}")
```

---

## Testing

### Writing Tests

- Place tests in the `tests/` directory
- Name test files as `test_*.py`
- Use descriptive test names

Example test:
```python
import pytest
from src.models.translation import ArabicTranslator

def test_translator_initialization():
    """Test that translator initializes correctly."""
    translator = ArabicTranslator()
    assert translator is not None

def test_translate_empty_string():
    """Test that empty string raises ValueError."""
    translator = ArabicTranslator()
    with pytest.raises(ValueError):
        translator.translate("")
```

### Running Tests

Run all tests:
```bash
pytest tests/
```

Run with coverage:
```bash
pytest --cov=src tests/
```

Run specific test file:
```bash
pytest tests/test_translation.py
```

### Test Coverage

- Aim for **>80% code coverage**
- Focus on critical paths and edge cases
- Test error handling

---

## Pull Request Process

### Before Submitting

1. **Update your branch** with latest upstream changes:
   ```bash
   git fetch upstream
   git rebase upstream/main
   ```

2. **Run tests** and ensure they pass:
   ```bash
   pytest tests/
   ```

3. **Format code**:
   ```bash
   black src/
   ```

4. **Check code quality**:
   ```bash
   flake8 src/
   mypy src/
   ```

5. **Update documentation** if needed

### Submitting the Pull Request

1. **Push to your fork**:
   ```bash
   git push origin feature/your-feature-name
   ```

2. **Create Pull Request** on GitHub with:
   - Clear title describing the change
   - Detailed description of what and why
   - Reference related issues (e.g., "Fixes #123")
   - Screenshots/examples if applicable

3. **PR Template**:
   ```markdown
   ## Description
   Brief description of changes

   ## Type of Change
   - [ ] Bug fix
   - [ ] New feature
   - [ ] Documentation update
   - [ ] Performance improvement
   - [ ] Code refactoring

   ## Testing
   - [ ] Added tests for new functionality
   - [ ] All tests pass locally
   - [ ] Updated documentation

   ## Checklist
   - [ ] Code follows style guidelines
   - [ ] Self-review completed
   - [ ] Comments added for complex code
   - [ ] No new warnings generated
   ```

### Review Process

- Maintainers will review your PR
- Address feedback and requested changes
- Once approved, your PR will be merged

---

## Reporting Bugs

### Before Reporting

1. **Check existing issues** to avoid duplicates
2. **Update to latest version** and verify bug still exists
3. **Gather information**:
   - Python version
   - Operating system
   - Error messages/stack traces
   - Steps to reproduce

### Bug Report Template

```markdown
**Describe the bug**
Clear description of the issue

**To Reproduce**
Steps to reproduce:
1. Run '...'
2. Click on '...'
3. See error

**Expected behavior**
What you expected to happen

**Actual behavior**
What actually happened

**Environment**
- OS: [e.g., Ubuntu 22.04]
- Python: [e.g., 3.10.5]
- Package versions: [paste `pip freeze` output]

**Additional context**
Any other relevant information
```

---

## Suggesting Features

### Feature Request Template

```markdown
**Feature Description**
Clear description of the proposed feature

**Use Case**
Why is this feature needed? Who will benefit?

**Proposed Solution**
How should this work?

**Alternatives Considered**
Other approaches you've thought about

**Additional Context**
Mockups, examples, references
```

---

## Development Guidelines

### Project Structure

```
src/
├── models/          # ML model wrappers
├── utils/           # Utility functions
└── app.py          # Main application

tests/              # Test files
notebooks/          # Jupyter notebooks
```

### Adding New Models

1. Create new file in `src/models/`
2. Inherit from appropriate base class
3. Add comprehensive docstrings
4. Include error handling
5. Add tests
6. Update `__init__.py`

### Adding New Utilities

1. Create new file in `src/utils/`
2. Keep functions focused and reusable
3. Add type hints
4. Document thoroughly
5. Add tests

### Modifying Configuration

- Update `config.yaml` with new options
- Add validation in application code
- Update README with new configuration options
- Maintain backward compatibility when possible

---

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

## Questions?

- Open an issue with the "question" label
- Start a discussion in GitHub Discussions
- Check existing documentation first

---

## Thank You!

Your contributions make this project better for everyone in the Arabic NLP community. We appreciate your time and effort!
