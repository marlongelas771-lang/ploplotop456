import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
import numpy as np
import math
import random


t = 1 # taille min : 0.4  max : 2
difficulté, difficulté1, difficulté2 = 1,10, 10 # min: 2  max: 7  difficulté >= (difficulté1 ^ difficulté2)
display = (1200, 800)
# Définition des sommets du cube
vertices0 = np.array([
    [-t, -t, -t], [t, -t, -t], [t, t, -t], [-t, t, -t],
    [-t, -t,  t], [t, -t,  t], [t, t,  t], [-t, t,  t]
], dtype=float)

edges = [(0,1), (1,2), (2,3), (3,0), (4,5), (5,6),
         (6,7), (7,4),(0,4), (1,5), (2,6), (3,7)]
faces = [(1,2,6,5), (4,7,3,0), (2,3,7,6), (0,1,5,4), (4,5,6,7), (0,1,2,3)]
#           [x, -x, y, -y, z, -z]
NORMALS = {'x':  np.array([ 1,0,0]),'-x': np.array([-1,0,0]),'y':  np.array([0, 1,0]),'-y': np.array([0,-1,0]),'z':  np.array([0,0, 1]),'-z': np.array([0,0,-1])}

colors = [(1, 0, 0, 0.5), (0, 1, 0, 0.5), (0, 0, 1, 0.5),
          (1, 1, 0, 0.5), (1, 0, 1, 0.5), (0, 1, 1, 0.5)]
step = (2 * t) / max([difficulté,difficulté1, difficulté2])  # Distance entre chaques noeuds
origine = -t + step / 2

def generation_noeud_et_adjacence():
    liste_noeuds_simplifier = []
    vrai_liste_noeuds = []
    liste_adjacence = {}
    index_to_sommet_cube = {}
    position_to_index = {}
    index_depart = None
    index_arrivee = None
    index = 0
    demi_taille = step / 2
    # Génération : index i, j, k comme clés
    for i in range(difficulté):
        for j in range(difficulté1):
            for k in range(difficulté2):
                pos = (i, j, k)  # Entier pur, Calcule simplifier pour la liste d'adjacence
                liste_noeuds_simplifier.append(pos)
                position_to_index[pos] = index
                # Calcul de la vraie position
                x = origine + i * step
                y = origine + j * step
                z = origine + k * step
                vrai_liste_noeuds.append((x, y, z))
                # Cube centré sur le nœud
                cube_vertices = [
                    [x - demi_taille, y - demi_taille, z - demi_taille],[x + demi_taille, y - demi_taille, z - demi_taille],
                    [x + demi_taille, y + demi_taille, z - demi_taille],[x - demi_taille, y + demi_taille, z - demi_taille],
                    [x - demi_taille, y - demi_taille, z + demi_taille],[x + demi_taille, y - demi_taille, z + demi_taille],
                    [x + demi_taille, y + demi_taille, z + demi_taille],[x - demi_taille, y + demi_taille, z + demi_taille]
                ]
                index_to_sommet_cube[index] = cube_vertices

                if i == 0 and j == (difficulté1 - 1) and k == (difficulté2 - 1):
                    index_depart = index
                if i == (difficulté - 1) and j == 0 and k == 0:
                    index_arrivee = index
                index += 1
    # Génération de la liste d’adjacence
    directions, directions_simple, repère = [(1,0,0), (-1,0,0), (0,1,0), (0,-1,0), (0,0,1), (0,0,-1)], ['x','-x','y','-y','z','-z'], ['x', 'y', 'z']
    for i, (x, y, z) in enumerate(liste_noeuds_simplifier):
        voisins = []
        for dx, dy, dz in directions:
            voisin = (x + dx, y + dy, z + dz)
            if voisin in position_to_index:
                voisins.append(position_to_index[voisin])
            else:
                voisins.append(None)  # Pas de voisin dans cette direction
        liste_adjacence[i] = voisins
    # Nettoyage
    del position_to_index, index, x, y, z, pos, voisins, voisin, liste_noeuds_simplifier, directions, demi_taille
    return vrai_liste_noeuds, len(vrai_liste_noeuds), liste_adjacence, index_depart, index_arrivee, index_to_sommet_cube, directions_simple, repère

liste_noeuds, nb_noeuds, liste_adjacence, index_depart, index_arrivee, index_to_sommet_cube, direction, repère = generation_noeud_et_adjacence()

def génération_parcours_et_arborescence():
    # clef : noeud parent, valeur : liste de noeuds enfants
    arbre, mémoire, suivant, route, chemin_principal, f = {},[index_arrivee], index_arrivee, [index_arrivee], [], False
    # Exploration : On vas générer l'arbre en partant de index_arrivee
    while len(mémoire)<nb_noeuds:
        position = route[-1]
        voisins = liste_adjacence[position]
        vrai_voisins  =  [v for v in voisins if not v == None and v not in mémoire]
        if not vrai_voisins:
            route.pop()
            if not f:
                chemin_principal.pop()
            continue
        suivant = random.choice(vrai_voisins)
        route.append(suivant)
        mémoire.append(suivant)
        if not f:
            chemin_principal.append(suivant)
        if suivant == index_depart:
            f = True
        if position not in arbre.keys():
            arbre[position] = [(suivant, direction[voisins.index(suivant)])]
        else:
            arbre[position].append((suivant, direction[voisins.index(suivant)]))
    # Nettoyage manuel explicite
    del mémoire, suivant, voisins, route, position, vrai_voisins, f
    return chemin_principal, arbre

chemin, arbre = génération_parcours_et_arborescence()

liaisons_noeuds_precalculees = []
for parent, enfants in arbre.items():
    for enfant in enfants:
        liaisons_noeuds_precalculees.append((liste_noeuds[parent], liste_noeuds[enfant[0]], (parent in chemin and enfant[0] in chemin)))
del parent, enfant
def draw_chemin():
    glLineWidth(2)
    glBegin(GL_LINES)
    for pos_parent, pos_enfant, is_in_path in liaisons_noeuds_precalculees:
        glColor3f(1.0, 0, 0) if is_in_path else glColor3f(1.0, 1.0, 1.0)
        glVertex3fv(pos_parent)
        glVertex3fv(pos_enfant)
    glEnd()

def recherche_vect_parent(valeur):
    for i in arbre.values():
        for j in range(len(i)):
            if i[j][0] == valeur:
                return i[j][1]

liaisons_sommets_precalculees, murs = [], []#[noeud_parent, noeud_enfant], rien pourl'instant
un = True
for parent, enfants in arbre.items():
    for enfant in enfants:
        vect_parent, vect_enf = recherche_vect_parent(parent), enfant[1]
        face_enf = faces[direction.index(vect_enf)]
        n = 4 # parce que les tubes sont des pavés
        sommets, sommets_enfant = index_to_sommet_cube[parent], index_to_sommet_cube[enfant[0]]
        """
        if un:# Racine
            un = False
            if len(arbre[parent])==1:# Si la racine n'a qu'un enfant/ pas parfait
                face_départ = faces[direction.index(vect_enf)-1]
                for i in range(3):
                    liaisons_sommets_precalculees.append((sommets[face_départ[i]],sommets[face_départ[i+1]]))
                liaisons_sommets_precalculees.append((sommets[face_départ[0]], sommets[face_départ[-1]]))
                if vect_enf == '-x':#  face gauche
                        for i in range(n):
                            liaisons_sommets_precalculees.append((sommets[faces[direction.index(vect_enf)-1][i]],sommets_enfant[face[i]]))
                    if vect_enf == 'x':#   face droite
                        for i in range(n):
                            liaisons_sommets_precalculees.append((sommets[faces[direction.index(vect_enf)+1][i]],sommets_enfant[face[i]]))
                    if vect_enf == '-y':#  face inférieur
                        for i in range(n):
                            liaisons_sommets_precalculees.append((sommets[face[i-2]-2],sommets_enfant[face[i]]))
                    if vect_enf == 'y':#   face supérieur
                        for i in range(n):
                            print(sommets[face[i]])
                            liaisons_sommets_precalculees.append((sommets[face[i-3]-6],sommets_enfant[face[i-1]]))# -3, -6 , -1
                    if vect_enf == '-z':#  face arrière
                        for i in range(n):
                            liaisons_sommets_precalculees.append((sommets[face[i]+4],sommets_enfant[face[i]]))
                    if vect_enf == 'z':#   face avant
                        for i in range(n):
                            liaisons_sommets_precalculees.append((sommets[face[i]-4],sommets_enfant[face[i]]))
            else:
                pass"""
            
        if enfant[0] in arbre:# Si pas une impasse
            next_enfants = arbre[enfant[0]]
            if len(next_enfants) == 1:
                vect_ptit_enf_1 = next_enfants[0][1]
                if vect_enf == vect_ptit_enf_1 :# Vecteur direction du cube petit-enfant/Si ligne droite/avec l'arbre simplifier il n'y aura pas besoin
                    for i in range(n):
                        liaisons_sommets_precalculees.append((sommets[face_enf[i]],sommets_enfant[face_enf[i]]))
                else:# Si c'est un virage
                    for i in range(n):
                        for k in range(n):
                            if face_enf[i] not in faces[direction.index(vect_ptit_enf_1)] and face_enf[k] not in faces[direction.index(vect_ptit_enf_1)] and face_enf[k] != face_enf[i] :
                                liaisons_sommets_precalculees.append((sommets[face_enf[i]],sommets_enfant[face_enf[i]]))
                                liaisons_sommets_precalculees.append((sommets_enfant[face_enf[i]],sommets_enfant[face_enf[k]]))
                            if face_enf[i] in faces[direction.index(vect_ptit_enf_1)] and face_enf[k] in faces[direction.index(vect_ptit_enf_1)] and face_enf[k] != face_enf[i]:
                                liaisons_sommets_precalculees.append((sommets[face_enf[i]],sommets[face_enf[k]]))
                            if face_enf[i] in faces[direction.index(vect_ptit_enf_1)] and face_enf[k] not in faces[direction.index(vect_ptit_enf_1)]:
                                for f in range(len(repère)):
                                    if f != repère.index(vect_enf[-1]) and f != repère.index(vect_ptit_enf_1[-1]):
                                        même_ligne = f
                                if sommets_enfant[face_enf[i]][même_ligne] == sommets_enfant[face_enf[k]][même_ligne]:
                                    liaisons_sommets_precalculees.append((sommets_enfant[face_enf[i]],sommets_enfant[face_enf[k]]))
            if len(next_enfants) == 2:
                vect_ptit_enf_1 = next_enfants[0][1]
                vect_ptit_enf_2 = next_enfants[1][1]
                if vect_ptit_enf_1 == vect_enf or vect_ptit_enf_2 == vect_enf :
                    if vect_enf == vect_ptit_enf_1:# Si l'enfant 1 est droit et l'autre non
                        for i in range(n):
                            for k in range(n):
                                if face_enf[i] in faces[direction.index(vect_ptit_enf_1)] and face_enf[k] in faces[direction.index(vect_ptit_enf_1)] and face_enf[i] not in faces[direction.index(vect_ptit_enf_2)] and face_enf[k] not in faces[direction.index(vect_ptit_enf_2)] and face_enf[k] != face_enf[i] :
                                    liaisons_sommets_precalculees.append((sommets[face_enf[i]],sommets_enfant[face_enf[i]]))
                                if face_enf[i] in faces[direction.index(vect_ptit_enf_2)] and face_enf[k] in faces[direction.index(vect_ptit_enf_2)] and face_enf[k] != face_enf[i]:
                                    liaisons_sommets_precalculees.append((sommets[face_enf[i]],sommets[face_enf[k]]))
                else:
                    if vect_ptit_enf_1 == ("-" + vect_ptit_enf_2) or vect_ptit_enf_2 == ("-" + vect_ptit_enf_1):# Si ça forme un T
                        for i in range(n):
                            for k in range(n):
                                if face_enf[i] in faces[direction.index(vect_ptit_enf_1)] and face_enf[k] in faces[direction.index(vect_ptit_enf_2)] and face_enf[k] != face_enf[i]:
                                    for f in range(len(repère)):
                                        if f != repère.index(vect_enf[-1]) and f != repère.index(vect_ptit_enf_1[-1]):
                                            même_ligne = f
                                    if sommets_enfant[face_enf[i]][même_ligne] == sommets_enfant[face_enf[k]][même_ligne]:
                                        liaisons_sommets_precalculees.append((sommets_enfant[face_enf[i]],sommets_enfant[face_enf[k]]))
                    else:
                        pass
            if len(next_enfants)== 4:
                vect_ptit_enf_1 = next_enfants[0][1]
                vect_ptit_enf_2 = next_enfants[1][1]
                vect_ptit_enf_3 = next_enfants[2][1]
                vect_ptit_enf_4 = next_enfants[3][1]
                if vect_ptit_enf_1 == vect_enf or vect_ptit_enf_2 == vect_enf or vect_ptit_enf_3 == vect_enf or vect_ptit_enf_4 == vect_enf :
                    pass
                
                
                else:
                    for i in range(n):
                        liaisons_sommets_precalculees.append((sommets[face_enf[i]],sommets_enfant[face_enf[i]]))
                    for i in range(3):
                        liaisons_sommets_precalculees.append((sommets[face_enf[i]],sommets[face_enf[i+1]]))
                    liaisons_sommets_precalculees.append((sommets[face_enf[0]], sommets[face_enf[-1]]))

            if len(next_enfants)== 5:
                for i in range(5):
                    if next_enfants[i][1] == vect_enf :
                        for i in range(n):
                            liaisons_sommets_precalculees.append((sommets[face_enf[i]],sommets_enfant[face_enf[i]]))
                        for i in range(3):
                            liaisons_sommets_precalculees.append((sommets[face_enf[i]],sommets[face_enf[i+1]]))
                        liaisons_sommets_precalculees.append((sommets[face_enf[0]], sommets[face_enf[-1]]))
                        for i in range(3):
                            liaisons_sommets_precalculees.append((sommets_enfant[face_enf[i]],sommets_enfant[face_enf[i+1]]))
                        liaisons_sommets_precalculees.append((sommets_enfant[face_enf[0]], sommets_enfant[face_enf[-1]]))
        else:# Si nous allons vers une impasse
            for i in range(n):
                liaisons_sommets_precalculees.append((sommets[face_enf[i]],sommets_enfant[face_enf[i]]))
            for i in range(3):
                liaisons_sommets_precalculees.append((sommets_enfant[face_enf[i]],sommets_enfant[face_enf[i+1]]))
            liaisons_sommets_precalculees.append((sommets_enfant[face_enf[0]], sommets_enfant[face_enf[-1]]))


def supprimer_doublons_tuples(liste_tuples):
    vus, resultat = [], []
    for tup in liste_tuples:
        cle, deja_vu = tuple(sorted(tup)), False  # forme canonique triée
        for v in vus:
            if v == cle:
                deja_vu = True
                break
        if not deja_vu:
            vus.append(cle)
            resultat.append(tup)  # on garde la version originale
    del vus
    return resultat
liaisons_sommets_precalculees, murs = supprimer_doublons_tuples(liaisons_sommets_precalculees), []

def draw_sommet():
    glLineWidth(2)
    glBegin(GL_LINES)
    glColor3f(0, 0, 1)
    for point_parent, point_enfant in liaisons_sommets_precalculees:
        glVertex3fv(point_parent)
        glVertex3fv(point_enfant)
    glEnd()
    '''
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glBegin(GL_QUADS)
    for i, face in enumerate(murs):
        glColor4fv(colors[i])
        for vertex in face:
            glVertex3fv(vertices[vertex])
    glEnd()'''
def draw_faces():
    glLineWidth(2)
    glBegin(GL_LINES)
    for pos_parent, pos_enfant in liaisons_sommets_precalculees:
        glVertex3fv( index_to_sommet_cube[parent][faces[i][j]] )
        glVertex3fv( index_to_sommet_cube[enfant[0]][faces[i][j]] )
    glEnd()

idex_d, index_a = liste_noeuds[index_depart], liste_noeuds[index_arrivee]

def draw_Noeud():
    for point in liste_noeuds:
        glPushMatrix()
        glTranslatef(point[0], point[1], point[2])  # Positionner la balle
        if point == idex_d:
            glColor3f(1, 1, 0)
        elif point == index_a:
            glColor3f(0, 1, 0)
        else:
            glColor3f(1, 1, 1)  # Couleur de la balle (blanc)
        gluSphere(gluNewQuadric(),0.01, 20, 20)  # Dessiner la sphère
        glPopMatrix()

def draw_cube(vertices):
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glBegin(GL_QUADS)
    for i, face in enumerate(faces):
        glColor4fv(colors[i])
        for vertex in face:
            glVertex3fv(vertices[vertex])
    glEnd()
    
    glDisable(GL_BLEND)
    glColor3f(0, 0, 0)
    glBegin(GL_LINES)
    for edge in edges:
        for vertex in edge:
            glVertex3fv(vertices[vertex])
    glEnd()

def draw_grid():
    glColor3f(1, 1, 1)
    glBegin(GL_LINES)
    for i in range(-5, 6):
        glVertex3f(i, -1.5, -5)
        glVertex3f(i, -1.5, 5)
        glVertex3f(-5, -1.5, i)
        glVertex3f(5, -1.5, i)
    glEnd()

quad = gluNewQuadric()
def draw_ball(ball):
    glPushMatrix()
    glTranslatef(*ball.pos)
    glColor3f(1, 1, 1)
    gluSphere(quad, ball.radius, 16, 16)
    glPopMatrix()

def get_rotation_matrix(rot_x, rot_y):
    angle_x, angle_y = math.radians(rot_x), math.radians(rot_y)
    rotation_x = np.array([
        [1, 0, 0],
        [0, math.cos(angle_x), -math.sin(angle_x)],
        [0, math.sin(angle_x), math.cos(angle_x)],
    ])
    rotation_y = np.array([
        [math.cos(angle_y), 0, math.sin(angle_y)],
        [0, 1, 0],
        [-math.sin(angle_y), 0, math.cos(angle_y)],
    ])
    return np.dot(rotation_y, rotation_x)

def orientation(rot_x, rot_y, global_rotation_y):
    front_vector = np.array([0, 0, -1])
    up_vector = np.array([0, 1, 0])

    rotation_matrix = get_rotation_matrix(rot_x, rot_y)
    rotated_up = np.dot(rotation_matrix, up_vector)

    camera_rotation_matrix = get_rotation_matrix(0, global_rotation_y)
    camera_direction = np.dot(camera_rotation_matrix, front_vector)

    return rotated_up[1] < 0, camera_direction[0] > 0, camera_direction[2] > 0

def reflect_velocity(velocity, normal):
    return velocity - 2 * np.dot(velocity, normal) * normal

class CubeCell:
    def __init__(self, center, size, open_faces):
        self.center = np.array(center, dtype=float)
        self.size = size
        self.open_faces = open_faces  # ex: {'x', '-z'}
        
class Ball:
    def __init__(self, position, radius):
        self.pos = np.array(position, dtype=float)
        self.vel = np.zeros(3)
        self.radius = radius
        
ball = Ball(idex_d, radius=step * 0.2)
gravity = np.array([0, -9.81, 0]) * 0.01
cells = {}#Class de chaques noeud
for parent, enfants in arbre.items():
    center = np.array(liste_noeuds[parent])
    open_faces = set()
    # ouverture vers le parent
    vect_parent = recherche_vect_parent(parent)
    if vect_parent:
        open_faces.add(vect_parent)
    # ouvertures vers les enfants
    for enfant, direction_enfant in enfants:
        open_faces.add(direction_enfant)
    cells[parent] = CubeCell(center=center,size=step/2,open_faces=open_faces)




















def update_ball():
    global ball_position, ball_velocity, delta_time

    # Appliquer la gravité dans le référentiel du cube
    #gravity_cube = transform_to_cube_reference(gravity)
    #ball_velocity += gravity_cube * delta_time
    ball_velocity += gravity
    # Transformer la position et la vitesse de la balle dans le référentiel du cube
    ball_position_cube = np.dot(get_rotation_matrix(), (ball_position - np.array([0, 0, 0])))
    ball_velocity_cube = np.dot(get_rotation_matrix(), ball_velocity)


    # Calculer la force centrifuge
    omega_x = math.radians(angular_velocity_x)
    omega_y = math.radians(angular_velocity_y)
    r = np.array([ball_position_cube[0], ball_position_cube[1], ball_position_cube[2]])
    centrifugal_force = np.array([
        omega_y**2 * r[0] - omega_x * omega_y * r[1],
        omega_x**2 * r[1] - omega_x * omega_y * r[0],
        0  # Pas de force centrifuge le long de l'axe Z
    ])

    # Appliquer la force centrifuge à la vitesse de la balle
    ball_velocity_cube += centrifugal_force * delta_time
    open_face = []
    # Mise à jour de la position de la balle dans le référentiel du cube
    ball_position_cube += ball_velocity_cube * delta_time

    for i, axis in enumerate(['x', 'y','z']):
        normal, normal_neg = np.array([0,0,0]), np.array([0,0,0])
        normal[i] = 1
        normal_neg[i] = -1
        neg = '-' + axis
        pos = axis
    
        # face négative
        open_face = []
        if neg not in open_face:
            limit = -1 + ball_radius
            if ball_position_cube[i] < limit:
                ball_position_cube[i] = limit
                ball_velocity_cube = reflect_velocity(ball_velocity_cube, normal) * friction


        # face positive
        limit = 1 - ball_radius*1.8
        if ball_position_cube[i] > limit:
            ball_position_cube[i] = limit
            ball_velocity_cube = reflect_velocity(ball_velocity_cube, normal_neg) * friction
    # Retransformer la position et la vitesse de la balle dans le référentiel global
    ball_position = transform_to_global_reference(ball_position_cube)
    ball_velocity = transform_to_global_reference(ball_velocity_cube)


def collide_ball_in_cube(gravity, dt, ball, cell, R, restitution=0.7):
    ball.vel += gravity
    # Monde → local cube
    local_pos = np.dot(R, (ball.pos - np.array([0,0,0])))
    local_vel = np.dot(R, ball.vel)
    # Gravité globale
    #local_pos += local_vel *dt
    for i, axis in enumerate(repère):
        # face négative
        if '-' + axis not in cell.open_faces:
            limit = -1 + ball.radius*1.8
            if local_pos[i] < limit:
                local_pos[i] = limit
                local_vel = reflect_velocity(local_vel, NORMALS['-' + axis]) *0.95# friction


        # face positive
        if axis not in cell.open_faces:
            limit =1 - ball.radius*1.8
            if local_pos[i] > limit:
                local_pos[i] = limit
                local_vel = reflect_velocity(local_vel, NORMALS[axis])* 0.95


    # Local → monde
    ball.pos = np.dot(np.linalg.inv(R), local_pos + np.array([0,0,0]))
    ball.vel = np.dot(np.linalg.inv(R), local_vel)

def main():
    pygame.init()
    pygame.display.set_mode(display, DOUBLEBUF | OPENGL)

    camera_distance = -5  # Distance de la caméra (zoom)
    min_zoom, max_zoom = -2, -11  # Limites du zoom

    rotating_cube = False
    rotating_scene = False
    last_pos = (0, 0)
    last_rot_x, last_rot_y = 0, 0
    global_rotation_y = 0
    cube_rotation_x = 0
    cube_rotation_y = 0
    cube_rotation_z = 0
    base_rotation_speed = 0.1  # Sensibilité de base de la rotation
    last_time = 0
    while True:
        current_time = pygame.time.get_ticks() / 1000  # Temps actuel en secondes
        dt = current_time - last_time  # Temps écoulé depuis la dernière frame
        last_time = current_time

        # Trouver le cube courant (simple, robuste)
        closest = min(cells.values(), key=lambda c: np.linalg.norm(ball.pos - c.center))

        # Appliquer collision
        for event in pygame.event.get():
            if event.type == QUIT:
                pygame.quit()
                return
            if event.type == MOUSEBUTTONDOWN:
                if event.button == 1:
                    mx, my = pygame.mouse.get_pos()
                    rotating_cube = (display[0]*0.343 < mx < display[0]*0.656 and display[1]*0.291 < my < display[1]*0.708)
                    rotating_scene = not rotating_cube
                    last_pos = (mx, my)
            if event.type == MOUSEBUTTONUP:
                if event.button == 1:
                    rotating_cube = False
                    rotating_scene = False
            if event.type == MOUSEMOTION:
                x, y = event.pos
                dx, dy = x - last_pos[0], y - last_pos[1]
                last_pos = (x, y)
                retourner, gauche, devant_dérrière = orientation(cube_rotation_x, cube_rotation_y, global_rotation_y)

                # Ajustement de la vitesse de rotation en fonction de la distance
                rotation_speed = base_rotation_speed * abs(camera_distance)*0.5

                if rotating_cube:
                    cube_rotation_y += (-dx * rotation_speed) if retourner else (dx * rotation_speed)
                    #if not gauche:
                    cube_rotation_x += (-dy * rotation_speed) if devant_dérrière else (dy * rotation_speed)
                    #else:cube_rotation_z += (-dy * rotation_speed) if devant_dérrière else (dy * rotation_speed)
                elif rotating_scene:
                    global_rotation_y += dx * rotation_speed
            if event.type == MOUSEWHEEL:
                camera_distance += event.y * 0.5
                camera_distance = max(max_zoom, min(min_zoom, camera_distance))

        glLoadIdentity()
        gluPerspective(45, (display[0] / display[1]), 0.1, 50.0)
        glTranslatef(0.0, 0.0, camera_distance)

        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glRotatef(global_rotation_y, 0, 1, 0)
        draw_grid()
        if cube_rotation_x != last_rot_x or cube_rotation_y != last_rot_y:
            glRotatef(cube_rotation_x, 1, 0, 0)
            glRotatef(cube_rotation_y, 0, 1, 0)
            glRotatef(cube_rotation_z, 0, 0, 1)
            last_rot_x, last_rot_y = last_pos[0], last_pos[0]

        draw_cube(vertices0)
        R = get_rotation_matrix(cube_rotation_x, cube_rotation_y)
        for cube in cells.values():
            collide_ball_in_cube(dt, gravity, ball, cube, R)
        draw_ball(ball)
        #draw_Noeud()
        #draw_chemin()
        draw_sommet()
        #draw_faces()

        pygame.display.flip()

if __name__ == "__main__":
    main()
# ## = Non prioritaire *
#Pour l'instant l'objectif
#    Parcours et génères le labyrinthe:
#         ##-améliorer les rotation, définir les lien ensuite les jointures
#         -stocker les jointures, les faces et les couleurs dans une liste
#         ##-Optimiser les calculer et la mémoire, pour utiliser moins de def
#     Génères les sommets 3D et les faces:
#         ##-Ajoutez des raccourcis clavier pour réinitialiser la vue
#         ##-Implémentez une option pour régénérer le labyrinthe
#         ##-Suppretion des élement inutile(libérer la mémoire)
#         -affichage des arêtes et des faces du labyrinthe
#         ##-donner un sens à l'affichage
#Physique du jeu:
#    -gestion (des collision, des forces) de la bille avec les faces du labyrinthe
#    -gestion du menu
#    -gestion des personnalistion(avec le menu)
#    -le rendre dimensionable à toutes les polyhèdres réguliers(cube, tétrahèdre,icosahèdre, octahèdre): liaison naturel,
#     prismique(triangulaire(tétrahèdre), cubique:(cube,tétrahèdre+octahèdre,pyramide bien orienter)): liaison prismique,
#     dimension 2 et (cercle) :spéciale.
#Mise au propre du code:
#    -enlever tout les codes inutile
#    -mettre beacoup de commentaire (avec un document d'explication du code pour expliquer : comment installer les modules, les lignes)
#Mise en ligne: Sur github   (ou bien faire ce don au projet nsi de l'année prochaine)
#Ou bien Proposer sur le marché comme appli payante
