from setuptools import setup, find_packages

APP_NAME = "pyrateshield"
APP_VERSION = "0.9"
APP_SCRIPT_NAME = "%s.py" % APP_NAME.lower()


def readme():
    with open('README.md') as f:
        return f.read()


setup(name='pyrateShield',
      python_requires='>=3.8',
      version='0.1',
      description='Generate radiation-dose maps',
      long_description=readme(),
      keywords='pyrateShield radiation radiology nuclear medicine',
      url='https://bitbucket.org/MedPhysNL/pyrateShield',
      author='Rob van Rooij, Marcel Segbers, Erik van Lunen',
      author_email='rvrooij@gmail.com',
      license='GNU GPLv3',
      packages=find_packages(),
      package_data={'pyrateshield.radtracer': ['MCNP.pickle']},
      install_requires=[
          'numpy',
          'scipy',
          'matplotlib',
          # https://stackoverflow.com/questions/62980464/cant-install-pyqt5-on-python-3-with-spyder-ide		
          'pyqt5==5.12; python_version<="3.8"',  #tested on 3.8 compatible with anaoconda
          'pyqt5; python_version>"3.8"', # python 3.9 needs latest version, no 3.9 version of anaconda yet. Check in future for compatability
          'pyqtwebengine==5.12; python_version<="3.8"',
          'pyqtwebengine; python_version>"3.8"',
          #'pillow',
          'pynrrd',
          'pyyaml',
           #'svglib',
          #'scikit-image',
          'imageio',
          'pandas',
          'psutil',
          'xlsxwriter',
          'xlrd',
          'qtawesome'],
          #'pyshield @ git+https://bitbucket.org/MedPhysNL/pyshield.git'],
      #test_suite='nose.collector',
      #tests_require=['nose', 'nose-cover3'],
      entry_points={
          'console_scripts': ['pyrateshield=pyrateshield.app:main'],
      },
      include_package_data=True,
      zip_safe=False)
