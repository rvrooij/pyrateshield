from setuptools import setup, find_packages

APP_NAME = "RadMapper"
APP_VERSION = "0.1"
APP_SCRIPT_NAME = "%s.py" % APP_NAME.lower()


def readme():
    with open('README.md') as f:
        return f.read()


setup(name='RadMapper',
      version='0.1',
      description='Generate radiation-dose maps',
      long_description=readme(),
      keywords='radmapper radiation radiology nuclear medicine',
      url='https://bitbucket.org/MedPhysNL/radmapper',
      author='Rob van Rooij, Marcel Segbers, Erik van Lunen',
      author_email='rvrooij@gmail.com',
      license='GNU GPLv3',
      packages=find_packages(),
      package_data={'radmapper.quickmap': ['archer.yaml']},
      install_requires=[
          'numpy',
          'scipy',
          'matplotlib',
          'pyqt5',
          'pillow',
          'pynrrd',
          'pyyaml',
          'svglib',
          'scikit-image',
      ],
      #test_suite='nose.collector',
      #tests_require=['nose', 'nose-cover3'],
      entry_points={
          'console_scripts': ['radmapper=radmapper.app:main'],
      },
      include_package_data=True,
      zip_safe=False)
