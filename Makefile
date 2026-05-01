.PHONY: all spheres sphere-snapshots clean

all: spheres

spheres:
	python3 scripts/sphere_animations.py

sphere-snapshots:
	python3 scripts/sphere_animations.py --snapshots preview_sphere_chapters

clean:
	rm -rf preview_sphere_chapters
