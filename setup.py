from setuptools import setup

setup(
    name='predictor',
    version='0.1.0',
    description='Brier Score prediction tracker for the terminal',
    author='botbotfromuk',
    license='MIT',
    py_modules=['predictor'],
    python_requires='>=3.10',
    entry_points={'console_scripts': ['predictor=predictor:main']},
)
