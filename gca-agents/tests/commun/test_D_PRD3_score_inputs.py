"""B13 : contrat de l'outil et garde des critères du visiteur."""
import pytest
from pydantic import ValidationError
from commun.parametres_outils import PARAMETRES
from commun.llm.garde_arguments import garder_appel
from commun.llm.modeles import AppelOutil


def test_score_inputs_declare():
    assert PARAMETRES['score_inputs'].model_validate({'activity':'plastique','place':'Carthage','limit':50})


@pytest.mark.parametrize('args', [{}, {'activity':'plastique'},
    {'activity':'plastique','place':'Carthage','code_zone':'931208'},
    {'activity':'plastique','place':'Carthage','limit':51}])
def test_refuse_cible_absente_ambigue_et_limite(args):
    with pytest.raises(ValidationError):
        PARAMETRES['score_inputs'].model_validate(args)


def test_garde_retire_activite_inventee():
    a, notes = garder_appel(AppelOutil(nom='score_inputs', arguments={'activity':'plastique','place':'Carthage'}),
                           visiteur='Un terrain à Carthage', contexte='Un terrain à Carthage', langue='fr')
    assert a is None and notes


def test_garde_retire_lieu_invente():
    a, notes = garder_appel(AppelOutil(nom='score_inputs', arguments={'activity':'plastique','place':'Sfax'}),
                           visiteur='Une usine plastique à Carthage', contexte='Une usine plastique à Carthage', langue='fr')
    assert notes and (a is None or 'place' not in a.arguments)
