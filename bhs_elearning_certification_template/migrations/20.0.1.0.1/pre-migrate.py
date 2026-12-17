def migrate(cr, version):
    cr.execute("""
        UPDATE survey_survey
           SET certification_report_layout = 'modern_bhs'
         WHERE certification_report_layout = 'bhs_certificate'
    """)
