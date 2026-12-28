import io

from odoo.tests import HttpCase, TransactionCase, tagged
from odoo.tools.pdf import PdfFileReader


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


@tagged('post_install', '-at_install')
class TestCertificatePdf(HttpCase):
    def _render_page(self, name, title, company):
        """ Return the page size, the background size and the left edge of each text run, in points. """
        self.env.company.name = company
        survey = self.env['survey.survey'].create({
            'title': title,
            'certification': True,
            'certification_report_layout': 'bhs_certificate',
            'scoring_success_min': 0,
        })
        answer = self.env['survey.user_input'].create({
            'survey_id': survey.id,
            'state': 'done',
            'partner_id': self.env['res.partner'].create({'name': name}).id,
        })
        report = self.env['ir.actions.report'].with_context(force_report_rendering=True)
        if report.get_pdf_engine_state('wkhtmltopdf') != 'ok':
            self.skipTest('wkhtmltopdf is not available')
        pdf, _ = report._render_qweb_pdf('survey.certification_report', answer.ids)
        reader = PdfFileReader(io.BytesIO(pdf))
        self.assertEqual(len(reader.pages), 1)
        page = reader.pages[0]
        images, text_starts = [], []

        def on_operand(operator, args, cm, tm):
            if operator == b'Do':
                images.append((abs(cm[0]), abs(cm[3])))

        def on_text(text, cm, tm, font, size):
            if text.strip():
                text_starts.append(tm[4] * cm[0] + cm[4])

        page.extract_text(visitor_operand_before=on_operand, visitor_text=on_text)
        self.assertEqual(len(images), 1)
        self.assertTrue(text_starts)
        return (float(page.mediabox.width), float(page.mediabox.height)), images[0], text_starts

    def test_pdf_background_and_text_area(self):
        cases = [
            ('Al', 'QA', 'X'),
            (
                'Maximiliana Alexandrovna Featherstonehaugh-Wellington',
                'Advanced Project Planning, Risk Management and Delivery for Distributed Teams 01',
                'Northgate International Industrial Supply and Logistics Holdings Limited',
            ),
        ]
        for case in cases:
            with self.subTest(case=case):
                page, image, text_starts = self._render_page(*case)
                # A smaller background leaves a visible strip on the right and bottom edges.
                self.assertGreaterEqual(image[0], page[0] - 1)
                self.assertGreaterEqual(image[1], page[1] - 1)
                # Text is centered; the shapes reach 53 mm from the left edge.
                self.assertGreater(min(text_starts), 53 * 72 / 25.4)
