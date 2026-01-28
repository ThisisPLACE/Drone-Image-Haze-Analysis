# Contributing to Drone Image Haze Analysis System

Thank you for your interest in contributing to this project! We welcome contributions from the community.

## How to Contribute

### Reporting Bugs

If you find a bug, please create an issue with:
- Clear description of the problem
- Steps to reproduce
- Expected vs actual behavior
- Your environment (OS, Python version, etc.)
- Sample images (if applicable)

### Suggesting Enhancements

We welcome feature suggestions! Please create an issue with:
- Clear description of the feature
- Use case / problem it solves
- Proposed implementation (if you have ideas)

### Pull Requests

1. **Fork the Repository**
   ```bash
   git clone https://github.com/PLACE-Tech/drone-haze-analysis.git
   cd drone-haze-analysis
   ```

2. **Create a Branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **Make Your Changes**
   - Follow PEP 8 style guidelines
   - Add docstrings to new functions
   - Update README.md if needed
   - Add tests if applicable

4. **Test Your Changes**
   ```bash
   python haze_analyzer.py ./test_images
   ```

5. **Commit Your Changes**
   ```bash
   git add .
   git commit -m "Add feature: your feature description"
   ```

6. **Push to Your Fork**
   ```bash
   git push origin feature/your-feature-name
   ```

7. **Create Pull Request**
   - Go to the original repository
   - Click "New Pull Request"
   - Select your branch
   - Provide clear description of changes

## Code Style Guidelines

### Python Style

- Follow [PEP 8](https://pep8.org/)
- Maximum line length: 100 characters
- Use meaningful variable names
- Add type hints where applicable

### Documentation

- Add docstrings to all functions
- Update README.md for new features
- Comment complex algorithms

### Example Function

```python
def analyze_image(image_path: str) -> dict:
    """
    Analyze a single image for haze conditions.
    
    Args:
        image_path: Path to the image file
    
    Returns:
        dict: Contains haze_score, contrast, brightness, and condition
    
    Raises:
        ValueError: If image cannot be read
    """
    # Implementation here
    pass
```

## Development Setup

### Prerequisites

- Python 3.7+
- pip

### Installation

```bash
# Clone your fork
git clone https://github.com/YOUR_USERNAME/drone-haze-analysis.git
cd drone-haze-analysis

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install development dependencies (if added)
pip install pytest black flake8
```

## Testing

Before submitting a pull request:

1. Test with various image types
2. Test with different directory structures
3. Verify CSV output format
4. Check performance with large datasets

## Areas for Contribution

We especially welcome contributions in these areas:

### High Priority
- [ ] Unit tests
- [ ] Support for TIFF/PNG formats
- [ ] GPU acceleration (CUDA)
- [ ] Progress bar visualization

### Medium Priority
- [ ] Web interface
- [ ] Real-time video feed analysis
- [ ] Additional metrics (sharpness, exposure)
- [ ] Machine learning classification

### Low Priority
- [ ] Mobile app
- [ ] Cloud deployment
- [ ] Database integration
- [ ] Advanced visualization tools

## Questions?

Feel free to:
- Open an issue for questions
- Email: tech@place.example.com
- Check existing issues/PRs first

## Code of Conduct

- Be respectful and inclusive
- Provide constructive feedback
- Focus on the code, not the person
- Help others learn and grow

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

Thank you for contributing to making drone imagery analysis better! 🚁✨