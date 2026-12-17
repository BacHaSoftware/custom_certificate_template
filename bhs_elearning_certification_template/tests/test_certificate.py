from odoo.tests import TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestCertificate(TransactionCase):
    def test_custom_layout_and_report_action_are_available(self):
        survey = self.env['survey.survey'].create({'title': 'Market Certificate Survey'})
        survey.certification_report_layout = 'bhs_certificate'
        self.assertEqual(survey.certification_report_layout, 'bhs_certificate')
        action = self.env.ref('bhs_elearning_certification_template.bhs_certification_report')
        self.assertEqual(action.model, 'survey.user_input')
        self.assertEqual(action.report_name, 'survey.certification_report_view')
        answer = self.env['survey.user_input'].create({'survey_id': survey.id})
        html, _ = action._render_qweb_html(action.report_name, [answer.id])
        self.assertIn(b'Certificate', html)
        self.assertIn(b'bhs_certificate_table', html)
        self.assertIn(b'certification_bg_bhs.png', html)
        self.assertNotIn(b'o_certification_number', html)

    def test_failed_certificate_does_not_claim_success(self):
        survey = self.env['survey.survey'].create({
            'title': 'Failed Certification',
            'certification': True,
            'certification_report_layout': 'bhs_certificate',
            'scoring_success_min': 50,
        })
        answer = self.env['survey.user_input'].create({'survey_id': survey.id, 'state': 'done'})
        self.assertFalse(answer.scoring_success)
        action = self.env.ref('bhs_elearning_certification_template.bhs_certification_report')
        html, _ = action._render_qweb_html(action.report_name, [answer.id])
        self.assertIn(b'Certification failed', html)
        self.assertIn(b'did not pass the certification', html)
        self.assertNotIn(b'has successfully completed', html)

