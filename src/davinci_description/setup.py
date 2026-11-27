import os
from glob import glob
from setuptools import setup, find_packages

package_name = 'davinci_description'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        # Εγκατάσταση των launch files
        (os.path.join('share', package_name, 'launch'), glob(os.path.join('launch', '*launch.py'))),
        # Εγκατάσταση των meshes
        (os.path.join('share', package_name, 'meshes'), glob(os.path.join('meshes', '*'))),
        (os.path.join('share', package_name, 'meshes', 'decimated'), glob(os.path.join('meshes', 'decimated', '*'))),
        (os.path.join('share', package_name, 'meshes', 'instruments'), glob(os.path.join('meshes', 'instruments', '*'))),
        # Εγκατάσταση των urdf/xacro files
        (os.path.join('share', package_name, 'urdf'), glob(os.path.join('urdf', '*'))),
        # Εγκατάσταση των rviz files
        (os.path.join('share', package_name, 'rviz'), glob(os.path.join('rviz', '*'))),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Dimitris',
    maintainer_email='dim@gmail.com',
    description='TODO: Package description',
    license='TODO: License declaration',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
        ],
    },
)
