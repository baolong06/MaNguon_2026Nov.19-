"""D31: BERT4Rec sửa lỗi chấm của RecBole 1.2.1.
Bản gốc: reconstruct_test_data đặt [MASK] tại vị trí len rồi luôn bỏ cột 0, nên mất sản phẩm đầu ([a] → [MASK]).
Ở đây: [MASK] đặt ngay sau sản phẩm cuối; chỉ khi chuỗi đã đầy (len = max_seq_length) mới dịch trái một ô.
Đầu ra lấy tại đúng vị trí [MASK]. Huấn luyện giữ nguyên bản gốc."""
import torch
from recbole.model.sequential_recommender.bert4rec import BERT4Rec


class BERT4RecP0B(BERT4Rec):
    def reconstruct_test_data(self, item_seq, item_seq_len):
        """Trả (chuỗi có [MASK], vị trí [MASK]); độ rộng ≤ max_seq_length."""
        b, w = item_seq.shape
        out = torch.cat((item_seq, item_seq.new_zeros(b, 1)), dim=1)            # [B, w+1]
        rows = torch.arange(b, device=item_seq.device)
        out[rows, item_seq_len] = self.mask_token
        pos = item_seq_len.clone()
        if w + 1 > self.max_seq_length:                                          # bỏ một cột để vừa position_embedding
            full = item_seq_len >= w                                             # chuỗi đầy: dịch trái một ô
            out = torch.where(full.unsqueeze(1), out[:, 1:], out[:, :-1])
            pos = torch.where(full, pos - 1, pos)
        return out, pos

    def _mask_output(self, interaction):
        seq, pos = self.reconstruct_test_data(interaction[self.ITEM_SEQ], interaction[self.ITEM_SEQ_LEN])
        return self.gather_indexes(self.forward(seq), pos)                       # [B, H]

    def predict(self, interaction):
        h = self._mask_output(interaction)
        item = interaction[self.ITEM_ID]
        return (h * self.item_embedding(item)).sum(dim=1) + self.output_bias[item]

    def full_sort_predict(self, interaction):
        h = self._mask_output(interaction)
        return h @ self.item_embedding.weight[: self.n_items].T + self.output_bias
