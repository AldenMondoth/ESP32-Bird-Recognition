cmake_minimum_required(VERSION 3.16)

# Include shared components from the repository root
set(EXTRA_COMPONENT_DIRS "../../components")

include($ENV{IDF_PATH}/tools/cmake/project.cmake)
project(data_collection)
