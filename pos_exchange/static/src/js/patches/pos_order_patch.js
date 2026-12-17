import { patch } from "@web/core/utils/patch";
import { PosOrder } from "@point_of_sale/app/models/pos_order";

patch(PosOrder.prototype, {
    /**
     * Overrides the core block that prevents adding positive-quantity products
     * to refund orders. With this patch, cashiers can add the exchange product
     * directly on the same refund receipt. The payment screen then shows the
     * net total: 0 for equal-value exchanges, positive if the new product costs
     * more (customer pays difference), negative if it costs less (partial refund).
     */
    isSaleDisallowed(values, options) {
        const hasRefundLine = this.lines.some((line) => line.getQuantity() < 0);
        if (this.isRefund && values.qty > 0 && hasRefundLine) {
            return false;
        }
        return super.isSaleDisallowed(...arguments);
    },

    /**
     * A refund receipt that also contains positive replacement lines is an
     * exchange. Using the normal refund sign (-1) flips the sign of those
     * positive lines, so their displayed price and stored subtotal contradict
     * the net total. Keep the regular sign (1) for mixed-sign exchange orders:
     * refunded lines show negative amounts, replacement lines positive amounts,
     * and the lines sum to the net total due.
     */
    get orderSign() {
        if (this.isRefund) {
            const hasNegative = this.lines.some((line) => line.getQuantity() < 0);
            const hasPositive = this.lines.some((line) => line.getQuantity() > 0);
            if (hasNegative && hasPositive) {
                return 1;
            }
        }
        return super.orderSign;
    },
});
