-- Upgrade legacy automatically extracted pages without treating them as verified law.
-- Restrict to legacy records with a publication date mistakenly used as effective date;
-- repeating this migration will not clear later human-verified extracts.
UPDATE legal.texts t SET in_force_from = NULL WHERE t.source_id = 'jort' AND t.in_force_from IS NOT NULL
 AND EXISTS (SELECT 1 FROM legal.articles a WHERE a.text_id = t.id AND a.number = 'texte intégral'
             AND a.valid_from IS NOT NULL AND a.source_id = 'jort');
UPDATE legal.articles SET verified = false, valid_from = NULL
 WHERE source_id = 'jort' AND number = 'texte intégral' AND valid_from IS NOT NULL;
