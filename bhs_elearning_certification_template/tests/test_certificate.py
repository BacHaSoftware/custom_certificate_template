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
        self.assertNotIn(b'o_certification_number', html)

