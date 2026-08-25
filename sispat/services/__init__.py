"""Serviços SisPat (QR Code e relatórios)."""

from .qrcode_service import build_barcode, build_qr_payload, parse_qr_payload

__all__ = [
    "build_barcode",
    "build_qr_payload",
    "parse_qr_payload",
]


def get_report_service(*args, **kwargs):
    from .report_service import ReportService

    return ReportService(*args, **kwargs)
